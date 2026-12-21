// What the app remembers: the pairing (key in the Keychain) and the last synced data (kept when offline).
import CryptoKit
import Security
import SwiftUI
import UIKit

enum Keychain {
    private static let query: [String: Any] = [
        kSecClass as String: kSecClassGenericPassword,
        kSecAttrService as String: "com.burhannexus.companion",
        kSecAttrAccount as String: "session-key",
    ]

    static func save(_ key: SymmetricKey) -> Bool {
        delete()
        var q = query
        q[kSecValueData as String] = key.withUnsafeBytes { Data($0) }
        q[kSecAttrAccessible as String] = kSecAttrAccessibleWhenUnlockedThisDeviceOnly
        return SecItemAdd(q as CFDictionary, nil) == errSecSuccess
    }

    static func load() -> SymmetricKey? {
        var q = query
        q[kSecReturnData as String] = true
        var out: AnyObject?
        guard SecItemCopyMatching(q as CFDictionary, &out) == errSecSuccess, let data = out as? Data else {
            return nil
        }
        return SymmetricKey(data: data)
    }

    static func delete() {
        SecItemDelete(query as CFDictionary)
    }
}

@MainActor
final class AppModel: ObservableObject {
    @Published var data = Snapshot()
    @Published var paired = false
    @Published var syncing = false
    @Published var status = ""
    @Published var lastSync: Date?

    private let defaults = UserDefaults.standard
    private let cache = FileManager.default.urls(for: .documentDirectory, in: .userDomainMask)[0]
        .appendingPathComponent("last_sync.json")

    var deviceId: String {
        if let id = defaults.string(forKey: "device_id") { return id }
        let id = UUID().uuidString.replacingOccurrences(of: "-", with: "").lowercased()
        defaults.set(id, forKey: "device_id")
        return id
    }

    init() {
        paired = Keychain.load() != nil && defaults.string(forKey: "server_id") != nil
        lastSync = defaults.object(forKey: "last_sync") as? Date
        if let raw = try? Data(contentsOf: cache), let saved = try? JSONDecoder().decode(Snapshot.self, from: raw) {
            data = saved
        }
    }

    func pair(_ server: Server, code: String) async throws {
        let key = try await API.pair(server, code: code, deviceId: deviceId, name: "iPhone \(UIDevice.current.model)")
        guard Keychain.save(key) else {
            throw APIError(code: "keychain", message: "Could not save the pairing on this phone")
        }
        defaults.set(server.serverId, forKey: "server_id")
        defaults.set(server.host, forKey: "host")
        defaults.set(server.port, forKey: "port")
        paired = true
        await sync()
    }

    func unpair() {
        Keychain.delete()
        ["server_id", "host", "port"].forEach { defaults.removeObject(forKey: $0) }
        paired = false
        status = ""
    }

    /// The last known address if it still answers, otherwise search the Wi-Fi.
    private func locate() async throws -> Server {
        let wanted = defaults.string(forKey: "server_id") ?? ""
        if let host = defaults.string(forKey: "host"),
           let s = try? await API.hello(host: host, port: defaults.integer(forKey: "port"), timeout: 2),
           s.serverId == wanted {
            return s
        }
        if let s = await Finder.discover().first(where: { $0.serverId == wanted }) {
            defaults.set(s.host, forKey: "host")
            defaults.set(s.port, forKey: "port")
            return s
        }
        throw APIError(code: "offline", message: "Computer not found on this Wi-Fi")
    }

    /// A failure changes only the status; the saved data stays as it is.
    func sync() async {
        guard paired, !syncing, let key = Keychain.load() else { return }
        syncing = true
        defer { syncing = false }
        do {
            let server = try await locate()
            let raw = try await API.call(server, key: key, deviceId: deviceId, op: "sync")
            data = try JSONDecoder().decode(Snapshot.self, from: raw)
            try? raw.write(to: cache, options: [.atomic, .completeFileProtection])
            lastSync = Date()
            defaults.set(lastSync, forKey: "last_sync")
            status = ""
        } catch let e as APIError {
            status = e.code == "not_paired" ? "This phone was removed on the computer. Pair again." : e.message
        } catch {
            status = "Sync failed"
        }
    }
}
