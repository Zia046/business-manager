// Protocol, encryption and data models. Same scheme as app/services/companion.py and the Android app.
// Foundation + CryptoKit only, so CI can run it on macOS against the real Python server.
import CryptoKit
import Foundation

struct APIError: LocalizedError {
    let code: String
    let message: String
    var errorDescription: String? { message }
}

struct Server: Identifiable, Equatable {
    var id: String { serverId }
    let host: String
    let port: Int
    let serverId: String
    let shop: String
    let publicKey: String
}

struct LedgerLine: Codable, Identifiable {
    var id: String
    var date: String
    var desc: String
    var debit: Double
    var credit: Double
    var balance: Double
}

struct Customer: Codable, Identifiable {
    var id: String
    var type: String
    var name: String
    var phone: String
    var total_purchase: Double
    var total_paid: Double
    var balance: Double
    var last_payment: String
    var overdue: Bool
    var overdue_reason: String
    var ledger: [LedgerLine]?
}

struct Summary: Codable {
    var total_outstanding: Double = 0
    var customers: Int = 0
    var today_recoveries: Double = 0
    var overdue_count: Int = 0
    var overdue_amount: Double = 0
}

struct SMSTemplate: Codable {
    var text: String = ""
    var version: Int = 0
}

/// The answer of op "sync" (only the parts this app shows).
struct Snapshot: Codable {
    var shop: String = ""
    var summary = Summary()
    var customers: [Customer] = []
    var template = SMSTemplate()
}

enum SMS {
    private static let slot = #"\(\s*(?<!\*)\*{4}(?!\*)\s*\)|(?<!\*)\*{4}(?!\*)"#

    static func hasSlot(_ text: String) -> Bool {
        text.range(of: slot, options: .regularExpression) != nil
    }

    static func amount(_ value: Double) -> String {
        let f = NumberFormatter()
        f.locale = Locale(identifier: "en_US_POSIX")
        f.numberStyle = .decimal
        f.usesGroupingSeparator = true
        f.groupingSize = 3
        f.groupingSeparator = ","
        f.maximumFractionDigits = 0
        f.roundingMode = .halfUp
        return f.string(from: NSNumber(value: value)) ?? String(Int(value.rounded()))
    }

    /// nil when the text has no **** (such a message must never be sent).
    static func render(_ text: String, balance: Double) -> String? {
        guard hasSlot(text) else { return nil }
        let out = text.replacingOccurrences(of: slot, with: amount(balance), options: .regularExpression)
        return hasSlot(out) ? nil : out
    }
}

enum Crypto {
    static func sessionKey(shared: SharedSecret, code: String, deviceId: String) -> SymmetricKey {
        let salt = Data(SHA256.hash(data: Data("BNBC1|\(code)|\(deviceId)".utf8)))
        return shared.hkdfDerivedSymmetricKey(using: SHA256.self, salt: salt,
                                              sharedInfo: Data("bnbc-session".utf8), outputByteCount: 32)
    }

    static func proof(_ key: SymmetricKey, _ text: String) -> String {
        HMAC<SHA256>.authenticationCode(for: Data(text.utf8), using: key)
            .map { String(format: "%02x", $0) }.joined()
    }
}

enum API {
    static let defaultPort = 47820

    private static func http(_ method: String, _ host: String, _ port: Int, _ path: String,
                             body: [String: Any]? = nil, timeout: TimeInterval) async throws -> [String: Any] {
        guard let url = URL(string: "http://\(host):\(port)\(path)") else {
            throw APIError(code: "invalid", message: "Wrong computer address")
        }
        var req = URLRequest(url: url, cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: timeout)
        req.httpMethod = method
        if let body {
            req.httpBody = try JSONSerialization.data(withJSONObject: body)
            req.setValue("application/json; charset=utf-8", forHTTPHeaderField: "Content-Type")
        }
        let data: Data, response: URLResponse
        do {
            (data, response) = try await URLSession.shared.data(for: req)
        } catch {
            throw APIError(code: "offline", message: "Could not reach the computer")
        }
        let obj = (try? JSONSerialization.jsonObject(with: data)) as? [String: Any] ?? [:]
        let status = (response as? HTTPURLResponse)?.statusCode ?? 0
        if status >= 400 || obj.isEmpty {
            throw APIError(code: obj["error"] as? String ?? "server",
                           message: obj["message"] as? String ?? "Error \(status)")
        }
        return obj
    }

    static func hello(host: String, port: Int = defaultPort, timeout: TimeInterval = 4) async throws -> Server {
        let o = try await http("GET", host, port, "/hello", timeout: timeout)
        guard o["app"] as? String == "BNBC" else {
            throw APIError(code: "not_bm", message: "Not a Business Manager")
        }
        return Server(host: host, port: port, serverId: o["server_id"] as? String ?? "",
                      shop: o["shop"] as? String ?? "", publicKey: o["pub"] as? String ?? "")
    }

    /// Returns the session key to keep in the Keychain.
    static func pair(_ server: Server, code: String, deviceId: String, name: String) async throws -> SymmetricKey {
        let mine = P256.KeyAgreement.PrivateKey()
        guard let der = Data(base64Encoded: server.publicKey) else {
            throw APIError(code: "server", message: "Bad answer from the computer")
        }
        let theirs = try P256.KeyAgreement.PublicKey(derRepresentation: der)
        let key = Crypto.sessionKey(shared: try mine.sharedSecretFromKeyAgreement(with: theirs),
                                    code: code, deviceId: deviceId)
        let answer = try await http("POST", server.host, server.port, "/pair", body: [
            "device_id": deviceId,
            "name": name,
            "pub": mine.publicKey.derRepresentation.base64EncodedString(),
            "proof": Crypto.proof(key, "pair|\(deviceId)"),
        ], timeout: 10)
        let serverId = answer["server_id"] as? String ?? ""
        guard Crypto.proof(key, "ok|\(serverId)") == answer["proof"] as? String else {
            throw APIError(code: "wrong_code", message: "The computer's answer could not be verified. Try again.")
        }
        return key
    }

    /// One encrypted request. Returns the "data" of the answer as JSON bytes.
    static func call(_ server: Server, key: SymmetricKey, deviceId: String, op: String,
                     args: [String: Any] = [:]) async throws -> Data {
        let plain = try JSONSerialization.data(withJSONObject: ["op": op, "args": args])
        let aad = Data(deviceId.utf8)
        let box = try AES.GCM.seal(plain, using: key, authenticating: aad)
        let answer = try await http("POST", server.host, server.port, "/api", body: [
            "d": deviceId,
            "n": Data(box.nonce).base64EncodedString(),
            "c": (box.ciphertext + box.tag).base64EncodedString(),
        ], timeout: 25)
        guard let nonce = Data(base64Encoded: answer["n"] as? String ?? ""),
              let sealed = Data(base64Encoded: answer["c"] as? String ?? ""), sealed.count >= 16 else {
            throw APIError(code: "server", message: "Bad answer from the computer")
        }
        let opened = try AES.GCM.open(
            AES.GCM.SealedBox(nonce: AES.GCM.Nonce(data: nonce), ciphertext: sealed.dropLast(16),
                              tag: sealed.suffix(16)),
            using: key, authenticating: aad)
        let out = (try JSONSerialization.jsonObject(with: opened)) as? [String: Any] ?? [:]
        guard out["ok"] as? Bool == true else {
            throw APIError(code: out["error"] as? String ?? "invalid", message: out["message"] as? String ?? "Error")
        }
        return try JSONSerialization.data(withJSONObject: out["data"] ?? [:], options: [.fragmentsAllowed])
    }
}
