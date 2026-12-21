// Pairs with the Python server and syncs, exactly as the app does.
import Foundation

func check(_ ok: Bool, _ what: String) {
    if !ok { fatalError("FAILED: \(what)") }
    print("ok: \(what)")
}

@main
struct Interop {
    static func main() async throws {
        check(SMS.render("Due (****) Rs", balance: 12500) == "Due 12,500 Rs", "template")
        check(SMS.render("no slot", balance: 1) == nil, "template without ****")
        let server = try await API.hello(host: "127.0.0.1")
        let device = "iostest0123456789"
        do {
            _ = try await API.pair(server, code: "000000", deviceId: device, name: "test")
            check(false, "wrong code refused")
        } catch let e as APIError {
            check(e.code == "wrong_code", "wrong code refused")
        }
        let key = try await API.pair(server, code: "123456", deviceId: device, name: "test")
        let raw = try await API.call(server, key: key, deviceId: device, op: "sync")
        let data = try JSONDecoder().decode(Snapshot.self, from: raw)
        check(data.customers.first?.name == "Ali" && data.customers.first?.balance == 12500, "sync")
        check(SMS.hasSlot(data.template.text), "template from computer")
    }
}
