// Finding the computer. iOS does not allow UDP broadcast without a special Apple entitlement,
// so instead of the Android "shout" we ask every address of this Wi-Fi's /24 for /hello.
import Foundation

enum Finder {
    /// IPv4 address of the Wi-Fi interface (en0).
    static func wifiAddress() -> String? {
        var list: UnsafeMutablePointer<ifaddrs>?
        guard getifaddrs(&list) == 0 else { return nil }
        defer { freeifaddrs(list) }
        var p = list
        while let item = p {
            defer { p = item.pointee.ifa_next }
            guard let addr = item.pointee.ifa_addr, addr.pointee.sa_family == UInt8(AF_INET),
                  String(cString: item.pointee.ifa_name) == "en0" else { continue }
            var host = [CChar](repeating: 0, count: Int(NI_MAXHOST))
            if getnameinfo(addr, socklen_t(addr.pointee.sa_len), &host, socklen_t(host.count),
                           nil, 0, NI_NUMERICHOST) == 0 {
                return String(cString: host)
            }
        }
        return nil
    }

    static func discover() async -> [Server] {
        guard let mine = wifiAddress() else { return [] }
        let parts = mine.split(separator: ".")
        guard parts.count == 4 else { return [] }
        let prefix = parts.prefix(3).joined(separator: ".")
        var found: [Server] = []
        // small batches, so the phone is not asked to open 254 connections at once
        for start in stride(from: 1, through: 254, by: 32) {
            await withTaskGroup(of: Server?.self) { group in
                for n in start...min(start + 31, 254) {
                    group.addTask { try? await API.hello(host: "\(prefix).\(n)", timeout: 1.5) }
                }
                for await s in group {
                    if let s { found.append(s) }
                }
            }
        }
        return found
    }
}
