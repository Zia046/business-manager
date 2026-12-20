package com.burhannexus.companion;

import android.app.AlertDialog;
import android.os.Bundle;
import android.text.Editable;
import android.text.InputType;
import android.text.TextWatcher;
import android.view.View;
import android.view.ViewGroup;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.TextView;

import com.burhannexus.companion.sync.Engine;
import com.burhannexus.companion.sync.Json;
import com.burhannexus.companion.sync.Op;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;

/** New Sale / Sale Return / New Purchase / Purchase Return - saved on the phone, sent to the computer by itself. */
public class DocActivity extends BaseActivity {
    private String kind;
    private boolean customerSide;
    private String partyKey;
    private Map<String, Object> party;
    private final List<Map<String, Object>> lines = new ArrayList<>();
    private Button partyButton;
    private LinearLayout linesBox;
    private EditText discount, cash, note;
    private TextView totalView, balanceView;
    private boolean filling;
    // sale payment, the same three ways as on the computer: Full Payment, Partial Payment, Credit
    static final String FULL = "full", PARTIAL = "partial", CREDIT = "credit";
    private String mode = CREDIT;
    private Button[] modeButtons;
    private TextView statusChip, prevView;
    private boolean fullTouched;          // Full Payment: the amount follows "remaining payable" until typed over

    static String title(String kind) {
        switch (kind) {
            case "sale": return "New Sale";
            case "sale_return": return "Sale Return";
            case "purchase": return "New Purchase";
            default: return "Purchase Return";
        }
    }

    @Override
    protected String screenKey() {
        return "new:" + kind;
    }

    @Override
    protected void onCreate(Bundle b) {
        kind = String.valueOf(getIntent().getStringExtra("kind"));
        super.onCreate(b);
        customerSide = kind.startsWith("sale");
        setTitle(title(kind));
        LinearLayout page = Ui.page(this);

        if ("sale".equals(kind) && (Local.engine(this).series() == null)) {
            page.addView(Ui.text(this, "Connect to the computer once (same Wi-Fi) before the first sale: the phone gets its own "
                    + "invoice numbers then. After that, sales work offline too.", 14, Ui.ORANGE, true));
        }
        partyButton = Ui.outlineButton(this, "");
        partyButton.setOnClickListener(v -> Pick.party(this, customerSide ? "customer" : "supplier", (k, row) -> setParty(k, row)));
        page.addView(partyButton, Ui.lp(this, 4));
        prevView = Ui.text(this, "", 14, Ui.TEXT, true);       // Previous Outstanding (red) / Customer Advance (green)
        prevView.setVisibility(View.GONE);
        page.addView(prevView, Ui.lp(this, 2));
        if ("sale".equals(kind)) {                       // default: walk-in customer, like the computer
            for (Map.Entry<String, Map<String, Object>> e : Local.engine(this).parties("customer").entrySet()) {
                if (Json.num(e.getValue().get("is_walkin")) != 0) { setParty(e.getKey(), e.getValue()); break; }
            }
        }
        if (party == null) setParty(null, null);

        linesBox = Ui.column(this);
        page.addView(linesBox, Ui.lp(this, 10));
        Button add = Ui.button(this, "+ Add Product", Ui.NAVY);
        add.setOnClickListener(v -> Pick.product(this, (k, p) -> addProduct(k, p)));
        page.addView(add, Ui.lp(this, 8));

        LinearLayout totals = Ui.card(this);
        if ("sale".equals(kind)) {
            discount = Pick.money(this, totals, "Bill discount");
            discount.addTextChangedListener(watch());
        }
        totalView = Pick.value(this, totals, "Total");
        totalView.setTextSize(22);
        totalView.setTextColor(Ui.NAVY);
        String cashLabel = "sale".equals(kind) ? "Paid now" : "purchase".equals(kind) ? "Paid to supplier"
                : "sale_return".equals(kind) ? "Cash refunded" : "Cash received back";
        if ("sale".equals(kind)) {
            totals.addView(Ui.text(this, "Payment", 13, Ui.MUTED, true), Ui.lp(this, 8));
            LinearLayout modes = Ui.row(this);
            String[][] spec = {{FULL, "Full Payment"}, {PARTIAL, "Partial"}, {CREDIT, "Credit"}};
            modeButtons = new Button[spec.length];
            for (int i = 0; i < spec.length; i++) {
                final String m = spec[i][0];
                Button mb = Ui.outlineButton(this, spec[i][1]);
                mb.setTextSize(13);
                mb.setTag(m);
                mb.setOnClickListener(v -> {
                    if (walkin() && !FULL.equals(m)) {
                        Ui.toast(this, "Walk-in customer pays in full. Select the customer's name for partial or credit.");
                        return;
                    }
                    setMode(m);
                });
                modeButtons[i] = mb;
                if (i > 0) modes.addView(Ui.gap(this, 6));
                modes.addView(mb, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1));
            }
            totals.addView(modes, Ui.lp(this, 4));
        }
        cash = Pick.money(this, totals, cashLabel);
        cash.addTextChangedListener(new TextWatcher() {
            public void beforeTextChanged(CharSequence s, int a, int c, int d) {}
            public void onTextChanged(CharSequence s, int a, int c, int d) {}
            public void afterTextChanged(Editable s) {
                if (filling) return;                     // our own fill-in: no second round (that looped for ever)
                if (FULL.equals(mode)) fullTouched = true;
                showTotals();
            }
        });
        balanceView = Ui.text(this, "", 14, Ui.TEXT, true);
        totals.addView(balanceView, Ui.lp(this, 4));
        if ("sale".equals(kind)) {
            LinearLayout chipRow = Ui.row(this);
            statusChip = Ui.chip(this, "", Ui.RED);
            chipRow.addView(statusChip);
            totals.addView(chipRow, Ui.lp(this, 6));
            setMode(walkin() ? FULL : CREDIT);   // a sale is never Paid unless the money is entered
        }
        note = Pick.field(this, totals, "Note", InputType.TYPE_CLASS_TEXT);
        page.addView(totals, Ui.lp(this, 12));

        Button save = Ui.button(this, "SAVE", Ui.RED);
        save.setOnClickListener(v -> {
            if (!save.isEnabled()) return;
            save.setEnabled(false);                        // one tap = one bill
            if (!save()) save.setEnabled(true);
        });
        page.addView(save, Ui.lp(this, 14));
        showLines();
    }

    private TextWatcher watch() {
        return new TextWatcher() {
            public void beforeTextChanged(CharSequence s, int a, int c, int d) {}
            public void onTextChanged(CharSequence s, int a, int c, int d) {}
            public void afterTextChanged(Editable s) { showTotals(); }
        };
    }

    private void setParty(String key, Map<String, Object> row) {
        partyKey = key;
        party = row;
        String who = customerSide ? "Customer" : "Supplier";
        partyButton.setText(row == null ? "Select " + who.toLowerCase() + " ▸"
                : who + ": " + Json.txt(row.get("name")) + "   (balance " + Ui.money(Json.num(row.get("balance"))) + ")  ▸");
        if ("sale".equals(kind) && prevView != null) {
            double b = balanceBefore();
            prevView.setVisibility(row == null || walkin() ? View.GONE : View.VISIBLE);
            if (b > 0.004) {
                prevView.setText("Previous Outstanding: Rs. " + Ui.money(b));
                prevView.setTextColor(Ui.RED);
            } else if (b < -0.004) {
                prevView.setText("Customer Advance: Rs. " + Ui.money(-b) + "  (used on this bill by itself)");
                prevView.setTextColor(Ui.GREEN);
            } else {
                prevView.setText("Previous Outstanding: Rs. 0");
                prevView.setTextColor(Ui.MUTED);
            }
        }
        if (modeButtons != null) setMode(walkin() ? FULL : CREDIT);
        else if (totalView != null) showTotals();
    }

    /** The customer's balance before this bill, from the phone's copy of his account (+ owes, - advance). */
    private double balanceBefore() {
        return party == null || walkin() ? 0 : Json.num(party.get("balance"));
    }

    private Map<String, Object> split() {
        return Engine.saleSplit(balanceBefore(), Engine.total(kind, data()), Pick.num(cash));
    }

    private boolean walkin() {
        return party != null && Json.num(party.get("is_walkin")) != 0;
    }

    private void setMode(String m) {
        mode = m;
        boolean w = walkin();
        for (Button b : modeButtons) {
            boolean on = m.equals(b.getTag());
            b.setBackground(on ? Ui.box(Ui.NAVY, Ui.dp(this, 10)) : Ui.outline(this, android.graphics.Color.WHITE, Ui.NAVY));
            b.setTextColor(on ? android.graphics.Color.WHITE : Ui.NAVY);
            b.setAlpha(w && !FULL.equals(b.getTag()) ? 0.35f : 1f);
        }
        if (cash == null) return;
        fullTouched = false;
        cash.setEnabled(PARTIAL.equals(m) || (FULL.equals(m) && !w));   // Full: may type more -> advance
        filling = true;
        try {
            if (CREDIT.equals(m)) cash.setText("0");
            else if (PARTIAL.equals(m)) cash.setText("");
        } finally {
            filling = false;
        }
        showTotals();
        if (PARTIAL.equals(m)) cash.requestFocus();
    }

    private boolean phone(Map<String, Object> p) {
        return Json.num(p.get("track_serial")) != 0;
    }

    private void addProduct(String key, Map<String, Object> p) {
        double price = customerSide ? Json.num(p.get("sale_price")) : Json.num(p.get("avg_cost"));
        if (!phone(p)) {
            for (Map<String, Object> l : lines) {
                if (key.equals(l.get("key"))) { l.put("qty", Json.num(l.get("qty")) + 1); showLines(); return; }
            }
            lines.add(Json.of("key", key, "name", p.get("name"), "qty", 1.0, "price", price, "discount", 0.0,
                    "buy", Pick.buyPrice(p), "stock", Json.num(p.get("qty"))));
            showLines();
            return;
        }
        long pid = Json.lng(p.get("id"));
        if ("sale".equals(kind) || "purchase_return".equals(kind)) {
            Pick.imei(this, pid, (imei, s) -> {
                for (Map<String, Object> l : lines) {
                    if (imei.equals(l.get("serial"))) { Ui.toast(this, "This IMEI is already on the bill"); return; }
                }
                lines.add(Json.of("key", key, "name", p.get("name"), "qty", 1.0, "price", price, "discount", 0.0,
                        "serial", imei));
                showLines();
            });
            return;
        }
        boolean dbl = "double".equals(p.get("imei_mode"));
        LinearLayout box = Ui.column(this);
        int pad = Ui.dp(this, 16);
        box.setPadding(pad, pad, pad, 0);
        String hint = "sale_return".equals(kind) ? "IMEI of the returned phone"
                : dbl ? "One phone per line: IMEI 1, IMEI 2" : "One IMEI per line (one line for each phone)";
        EditText input = Pick.field(this, box, hint, InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_MULTI_LINE);
        input.setMinLines("sale_return".equals(kind) ? 1 : 3);
        new AlertDialog.Builder(this).setTitle(Json.txt(p.get("name"))).setView(box).setNegativeButton("Cancel", null)
                .setPositiveButton("Add", (d, w) -> {
                    List<Object> serials = new ArrayList<>();
                    for (String row : input.getText().toString().split("\\n")) {
                        String[] parts = row.trim().split("[\\s,;]+");
                        if (parts.length == 0 || parts[0].isEmpty()) continue;
                        List<Object> pair = new ArrayList<>();
                        for (String x : parts) pair.add(x);
                        serials.add(pair);
                    }
                    if (serials.isEmpty()) { Ui.toast(this, "Type the IMEI"); return; }
                    if ("sale_return".equals(kind)) {
                        List<Object> first = Json.list(serials.get(0));
                        lines.add(Json.of("key", key, "name", p.get("name"), "qty", 1.0, "price", price, "discount", 0.0,
                                "serial", Json.txt(first.get(0))));
                    } else {
                        lines.add(Json.of("key", key, "name", p.get("name"), "qty", (double) serials.size(), "price", price,
                                "discount", 0.0, "serials", serials));
                    }
                    showLines();
                }).show();
    }

    private void showLines() {
        linesBox.removeAllViews();
        if (lines.isEmpty()) {
            linesBox.addView(Ui.text(this, "No products yet. Press + Add Product.", 14, Ui.MUTED, false));
        }
        for (int i = 0; i < lines.size(); i++) {
            final Map<String, Object> l = lines.get(i);
            LinearLayout card = Ui.card(this);
            LinearLayout top = Ui.row(this);
            top.addView(Ui.text(this, Json.txt(l.get("name")), 15, Ui.NAVY, true),
                    new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1));
            Button rm = Ui.button(this, "Remove", Ui.RED);
            rm.setTextSize(13);
            rm.setMinHeight(Ui.dp(this, 36));
            rm.setOnClickListener(v -> { lines.remove(l); showLines(); });
            top.addView(rm);
            card.addView(top);
            if (l.get("serial") != null) card.addView(Ui.text(this, "IMEI " + l.get("serial"), 12, Ui.MUTED, false));
            if (l.get("serials") != null) {
                StringBuilder sb = new StringBuilder();
                for (Object s : Json.list(l.get("serials"))) sb.append(sb.length() > 0 ? ", " : "").append(Json.list(s).get(0));
                card.addView(Ui.text(this, "IMEI " + sb, 12, Ui.MUTED, false));
            }
            if (customerSide && l.get("buy") != null) {
                card.addView(Ui.text(this, "Purchase " + Ui.money(Json.num(l.get("buy")))
                        + "  ·  Stock " + Pick.qty(Json.num(l.get("stock"))), 12, Ui.MUTED, false));
            }
            LinearLayout nums = Ui.row(this);
            boolean fixedQty = l.get("serial") != null || l.get("serials") != null;
            if (!fixedQty) {                                   // quantity  -  [qty]  +
                Button minus = Ui.outlineButton(this, "−");
                minus.setOnClickListener(v -> {
                    double q = Json.num(l.get("qty")) - 1;
                    if (q < 1) { Ui.toast(this, "Quantity cannot be less than 1. Use Remove to delete the line."); return; }
                    l.put("qty", q); showLines();
                });
                nums.addView(minus, new LinearLayout.LayoutParams(Ui.dp(this, 48), ViewGroup.LayoutParams.WRAP_CONTENT));
            }
            nums.addView(numBox(l, "qty", "Qty", !fixedQty), cell());
            if (!fixedQty) {
                Button plus = Ui.outlineButton(this, "+");
                plus.setOnClickListener(v -> { l.put("qty", Json.num(l.get("qty")) + 1); showLines(); });
                nums.addView(plus, new LinearLayout.LayoutParams(Ui.dp(this, 48), ViewGroup.LayoutParams.WRAP_CONTENT));
            }
            nums.addView(Ui.gap(this, 8));
            nums.addView(numBox(l, "price", "Price", true), cell());
            if ("sale".equals(kind)) {
                nums.addView(Ui.gap(this, 8));
                nums.addView(numBox(l, "discount", "Discount", true), cell());
            }
            card.addView(nums);
            linesBox.addView(card, Ui.lp(this, 6));
        }
        showTotals();
    }

    private LinearLayout.LayoutParams cell() {
        return new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1);
    }

    private LinearLayout numBox(Map<String, Object> l, String field, String label, boolean editable) {
        LinearLayout c = Ui.column(this);
        c.addView(Ui.text(this, label, 11, Ui.MUTED, false));
        EditText e = new EditText(this);
        e.setInputType(InputType.TYPE_CLASS_NUMBER | InputType.TYPE_NUMBER_FLAG_DECIMAL);
        e.setText(Pick.qty(Json.num(l.get(field))));
        e.setEnabled(editable);
        e.setSelectAllOnFocus(true);
        e.addTextChangedListener(new TextWatcher() {
            public void beforeTextChanged(CharSequence s, int a, int b, int d) {}
            public void onTextChanged(CharSequence s, int a, int b, int d) {}
            public void afterTextChanged(Editable s) {
                l.put(field, Pick.num(e));
                showTotals();
            }
        });
        c.addView(e);
        return c;
    }

    private Map<String, Object> data() {
        List<Object> items = new ArrayList<>();
        for (Map<String, Object> l : lines) {
            Map<String, Object> it = Json.of("product_id", Engine.ref(Json.txt(l.get("key"))), "qty", Json.num(l.get("qty")),
                    "price", Json.num(l.get("price")));
            if (Json.num(l.get("discount")) > 0) it.put("discount", Json.num(l.get("discount")));
            if (l.get("serial") != null) it.put("serial", l.get("serial"));
            if (l.get("serials") != null) it.put("serials", l.get("serials"));
            items.add(it);
        }
        Map<String, Object> d = Json.of("items", items, "note", note == null ? "" : note.getText().toString().trim());
        if (partyKey != null) d.put("party_id", Engine.ref(partyKey));
        if (discount != null) d.put("discount", Pick.num(discount));
        String cashKey = "sale".equals(kind) || "purchase".equals(kind) ? "paid" : "sale_return".equals(kind) ? "refunded" : "received";
        d.put(cashKey, cash == null ? 0 : Pick.num(cash));
        return d;
    }

    private void showTotals() {
        if (totalView == null || cash == null) return;
        double total = Engine.total(kind, data());
        totalView.setText(Ui.money(total));
        if ("sale".equals(kind) && FULL.equals(mode) && (!fullTouched || walkin())) {   // follows what is payable
            double payable = walkin() ? total : Json.num(Engine.saleSplit(balanceBefore(), total, 0).get("payable"));
            String full = Pick.qty(Engine.round2(payable));
            if (!full.equals(cash.getText().toString())) {
                filling = true;
                try {
                    cash.setText(full);
                } finally {
                    filling = false;
                }
            }
        }
        double left = total - Pick.num(cash);
        if ("sale".equals(kind)) {
            double paid = Pick.num(cash);
            Map<String, Object> sp = split();
            double applied = Json.num(sp.get("advance_applied")), billDue = Json.num(sp.get("bill_due"));
            double extra = Json.num(sp.get("extra"));
            StringBuilder h = new StringBuilder();
            if (applied > 0.004) {
                h.append("<font color='#1E8E4E'><b>Advance applied: ").append(Ui.money(applied)).append("</b></font><br>")
                        .append("<b>Remaining payable: ").append(Ui.money(Json.num(sp.get("payable")))).append("</b><br>");
            }
            h.append("Paid now: ").append(Ui.money(paid)).append("<br>");
            if (extra > 0.004) {
                h.append("<font color='#1E8E4E'><b>Extra Received: ").append(Ui.money(extra)).append("</b>");
                if (Json.num(sp.get("to_old_due")) > 0.004) {
                    h.append("<br>").append(Ui.money(Json.num(sp.get("to_old_due")))).append(" to old balance");
                }
                if (Json.num(sp.get("new_advance")) > 0.004) {
                    h.append("<br><b>Customer Advance: ").append(Ui.money(Json.num(sp.get("new_advance")))).append("</b>");
                }
                h.append("</font>");
            } else {
                h.append(billDue > 0.004 ? "<font color='#D32F3A'><b>" : "<b>")
                        .append("Bill outstanding: ").append(Ui.money(billDue)).append(billDue > 0.004 ? "</b></font>" : "</b>");
            }
            if (!walkin() && party != null) {
                double after = Json.num(sp.get("balance_after"));
                h.append("<br>Customer total after this bill: ").append(after < -0.004
                        ? "<font color='#1E8E4E'>" + Ui.money(-after) + " Advance</font>"
                        : "<font color='#D32F3A'>" + Ui.money(after) + " Due</font>");
            }
            balanceView.setText(android.text.Html.fromHtml(h.toString(), android.text.Html.FROM_HTML_MODE_LEGACY));
            String st = total <= 0.004 ? "" : billDue <= 0.004 ? Engine.PAID
                    : paid + applied > 0.004 ? Engine.PARTLY : Engine.UNPAID;
            if (statusChip != null) {
                statusChip.setText(st);
                statusChip.setBackground(Ui.box(statusColor(st), Ui.dp(this, 12)));
                statusChip.setVisibility(st.isEmpty() ? View.GONE : View.VISIBLE);
            }
            return;
        }
        balanceView.setText(customerSide ? ("sale".equals(kind) ? "On credit: " + Ui.money(left) : "Taken off the customer's account: " + Ui.money(left))
                : ("purchase".equals(kind) ? "On credit (we owe): " + Ui.money(left) : "Taken off the supplier's account: " + Ui.money(left)));
    }

    static int statusColor(String st) {
        return Engine.PAID.equals(st) ? Ui.GREEN : Engine.PARTLY.equals(st) ? Ui.ORANGE : Ui.RED;
    }

    private boolean save() {
        if ("sale".equals(kind) && PARTIAL.equals(mode)) {
            double total = Json.num(split().get("payable")), paid = Pick.num(cash);
            if (paid <= 0.004 || paid >= total - 0.004) {
                new AlertDialog.Builder(this).setTitle("Partial payment")
                        .setMessage("Enter the amount received now: more than 0 and less than " + Ui.money(total)
                                + ".\n(For the whole amount choose Full Payment; for nothing choose Credit.)")
                        .setPositiveButton("OK", null).show();
                return false;
            }
        }
        try {
            Op op = Local.engine(this).record(kind, data());
            Sync.now(this);
            Ui.toast(this, "Saved" + (op.docNo.isEmpty() ? "" : " - " + op.docNo) + ". It goes to the computer by itself.");
            startActivity(new android.content.Intent(this, DetailActivity.class)
                    .putExtra("kind", DetailActivity.docKind(kind)).putExtra("id", "op:" + op.opId));
            finish();
            return true;
        } catch (Engine.Invalid e) {
            new AlertDialog.Builder(this).setTitle("Cannot save").setMessage(e.getMessage()).setPositiveButton("OK", null).show();
            return false;
        }
    }
}
