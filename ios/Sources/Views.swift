import MessageUI
import SwiftUI

let navy = Color(red: 0.05, green: 0.18, blue: 0.42)
let brandRed = Color(red: 0.80, green: 0.09, blue: 0.11)

func money(_ v: Double) -> String { "Rs \(SMS.amount(v))" }

@main
struct CompanionApp: App {
    @StateObject private var model = AppModel()
    @Environment(\.scenePhase) private var phase

    var body: some Scene {
        WindowGroup {
            TabView {
                OutstandingView().tabItem { Label("Outstanding", systemImage: "person.2") }
                ReminderView().tabItem { Label("Reminders", systemImage: "message") }
                ConnectView().tabItem { Label("Computer", systemImage: "desktopcomputer") }
            }
            .tint(brandRed)
            .environmentObject(model)
            .task { await model.sync() }
        }
        .onChange(of: phase) { now in
            if now == .active { Task { await model.sync() } }
        }
    }
}

struct OutstandingView: View {
    @EnvironmentObject var model: AppModel
    @State private var search = ""
    @State private var overdueOnly = false

    private var shown: [Customer] {
        let q = search.trimmingCharacters(in: .whitespaces)
        return model.data.customers.filter {
            $0.balance > 0 && (!overdueOnly || $0.overdue)
                && (q.isEmpty || $0.name.localizedCaseInsensitiveContains(q) || $0.phone.contains(q))
        }.sorted { $0.balance > $1.balance }
    }

    var body: some View {
        NavigationStack {
            List {
                Section {
                    LabeledContent("Total outstanding", value: money(model.data.summary.total_outstanding))
                    LabeledContent("Recovered today", value: money(model.data.summary.today_recoveries))
                    LabeledContent("Overdue", value: "\(model.data.summary.overdue_count)")
                    Toggle("Overdue customers only", isOn: $overdueOnly)
                } footer: {
                    VStack(alignment: .leading) {
                        Text("Last sync: " + (model.lastSync?.formatted() ?? "Never"))
                        if !model.status.isEmpty { Text(model.status).foregroundColor(brandRed) }
                    }
                }
                ForEach(shown) { c in
                    NavigationLink { LedgerView(customer: c) } label: {
                        HStack {
                            VStack(alignment: .leading) {
                                Text(c.name).font(.headline).foregroundColor(navy)
                                Text(c.phone.isEmpty ? "No mobile number saved" : c.phone).font(.caption)
                                if c.overdue { Text(c.overdue_reason).font(.caption).foregroundColor(.orange) }
                            }
                            Spacer()
                            Text(money(c.balance)).foregroundColor(brandRed).bold()
                        }
                    }
                }
            }
            .navigationTitle(model.data.shop.isEmpty ? "Burhan Nexus" : model.data.shop)
            .searchable(text: $search, prompt: "Name or mobile number")
            .refreshable { await model.sync() }
            .toolbar { if model.syncing { ProgressView() } }
        }
    }
}

struct LedgerView: View {
    let customer: Customer

    var body: some View {
        List {
            Section {
                LabeledContent("Total purchase", value: money(customer.total_purchase))
                LabeledContent("Total paid", value: money(customer.total_paid))
                LabeledContent("Outstanding", value: money(customer.balance))
            }
            Section("Ledger") {
                ForEach(customer.ledger ?? []) { line in
                    VStack(alignment: .leading) {
                        Text(line.desc)
                        HStack {
                            Text(line.date)
                            Spacer()
                            if line.debit > 0 { Text("+ \(money(line.debit))").foregroundColor(brandRed) }
                            if line.credit > 0 { Text("- \(money(line.credit))").foregroundColor(.green) }
                            Text(money(line.balance)).bold()
                        }.font(.caption)
                    }
                }
            }
        }
        .navigationTitle(customer.name)
    }
}

/// One personalised message after another in the Messages composer; the user presses Send each time.
struct ReminderView: View {
    @EnvironmentObject var model: AppModel
    @State private var selected = Set<String>()
    @State private var queue: [Customer] = []
    @State private var current: Customer?
    @State private var alert = ""

    private var eligible: [Customer] {
        model.data.customers.filter { $0.balance > 0 && !$0.phone.isEmpty }
    }

    var body: some View {
        NavigationStack {
            List(eligible) { c in
                Button {
                    if selected.remove(c.id) == nil { selected.insert(c.id) }
                } label: {
                    HStack {
                        Image(systemName: selected.contains(c.id) ? "checkmark.circle.fill" : "circle")
                        VStack(alignment: .leading) {
                            Text(c.name).foregroundColor(navy)
                            Text(c.phone).font(.caption).foregroundColor(.secondary)
                        }
                        Spacer()
                        Text(money(c.balance)).foregroundColor(brandRed)
                    }
                }
            }
            .navigationTitle("SMS Reminders")
            .toolbar {
                ToolbarItem(placement: .navigationBarLeading) {
                    Button(selected.isEmpty ? "Select all" : "Clear") {
                        selected = selected.isEmpty ? Set(eligible.map(\.id)) : []
                    }
                }
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button("Send (\(selected.count))", action: start).disabled(selected.isEmpty)
                }
            }
            .sheet(item: $current, onDismiss: next) { c in
                Composer(phone: c.phone, text: SMS.render(model.data.template.text, balance: c.balance) ?? "") { cancelled in
                    if cancelled { queue = [] }
                    current = nil
                }.ignoresSafeArea()
            }
            .alert(alert, isPresented: Binding(get: { !alert.isEmpty }, set: { if !$0 { alert = "" } })) {
                Button("OK", role: .cancel) {}
            }
        }
    }

    private func start() {
        guard MFMessageComposeViewController.canSendText() else {
            alert = "This device cannot send SMS"
            return
        }
        guard SMS.hasSlot(model.data.template.text) else {
            alert = "The SMS template has no ****. Fix it on the computer and sync."
            return
        }
        queue = eligible.filter { selected.contains($0.id) }
        next()
    }

    private func next() {
        guard current == nil, !queue.isEmpty else { return }
        current = queue.removeFirst()
    }
}

struct Composer: UIViewControllerRepresentable {
    let phone: String
    let text: String
    let done: (_ cancelled: Bool) -> Void

    func makeCoordinator() -> Coordinator { Coordinator(done: done) }

    func makeUIViewController(context: Context) -> MFMessageComposeViewController {
        let vc = MFMessageComposeViewController()
        vc.recipients = [phone]
        vc.body = text
        vc.messageComposeDelegate = context.coordinator
        return vc
    }

    func updateUIViewController(_ vc: MFMessageComposeViewController, context: Context) {}

    final class Coordinator: NSObject, MFMessageComposeViewControllerDelegate {
        let done: (Bool) -> Void
        init(done: @escaping (Bool) -> Void) { self.done = done }
        func messageComposeViewController(_ controller: MFMessageComposeViewController,
                                          didFinishWith result: MessageComposeResult) {
            done(result == .cancelled)          // Cancel stops the whole queue
        }
    }
}

struct ConnectView: View {
    @EnvironmentObject var model: AppModel
    @State private var found: [Server] = []
    @State private var chosen: Server?
    @State private var address = ""
    @State private var code = ""
    @State private var note = ""
    @State private var busy = false

    var body: some View {
        NavigationStack {
            Form {
                if model.paired {
                    Section("Paired") {
                        Text(model.data.shop.isEmpty ? "Business Manager" : model.data.shop)
                        Button("Sync now") { Task { await model.sync() } }.disabled(model.syncing)
                        if !model.status.isEmpty { Text(model.status).foregroundColor(brandRed) }
                        Button("Unpair this phone", role: .destructive) { model.unpair() }
                    }
                } else {
                    Section {
                        Button("Search this Wi-Fi") { search() }.disabled(busy)
                        ForEach(found) { s in
                            Button("\(s.shop.isEmpty ? "Business Manager" : s.shop)  (\(s.host))") { chosen = s }
                        }
                        TextField("Or type the computer's address, e.g. 192.168.1.5", text: $address)
                            .keyboardType(.decimalPad)
                    } footer: {
                        Text("On the computer: Business Manager > Utilities > Mobile App, turn it on and press \"Pair a new phone\".")
                    }
                    Section {
                        TextField("6-digit code", text: $code).keyboardType(.numberPad)
                        Button("Pair") { pair() }.disabled(busy || code.count != 6)
                        if busy { ProgressView() }
                        if let chosen { Text("Selected: \(chosen.host)") }
                        if !note.isEmpty { Text(note) }
                    }
                }
            }
            .navigationTitle("Computer")
        }
    }

    private func search() {
        busy = true
        note = "Searching…"
        Task {
            found = await Finder.discover()
            chosen = found.count == 1 ? found[0] : nil
            note = found.isEmpty ? "No computer found. Type its address instead." : ""
            busy = false
        }
    }

    private func pair() {
        busy = true
        Task {
            do {
                let typed = address.trimmingCharacters(in: .whitespaces).replacingOccurrences(of: ",", with: ".")
                let server: Server
                if !typed.isEmpty {
                    server = try await API.hello(host: typed)
                } else if let chosen {
                    server = try await API.hello(host: chosen.host, port: chosen.port)
                } else {
                    throw APIError(code: "offline", message: "Search first, or type the computer's address")
                }
                try await model.pair(server, code: code)
                note = ""
                code = ""
            } catch {
                note = error.localizedDescription
            }
            busy = false
        }
    }
}
