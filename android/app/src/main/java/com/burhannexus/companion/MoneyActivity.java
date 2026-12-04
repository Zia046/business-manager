package com.burhannexus.companion;

import android.app.AlertDialog;
import android.os.Bundle;
import android.text.InputType;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.TextView;

import com.burhannexus.companion.sync.Engine;
import com.burhannexus.companion.sync.Json;

import java.util.Map;

/** Receive Payment (customer) / Pay Supplier / New Expense. */
public class MoneyActivity extends BaseActivity {
    private String kind, partyKey;
    private Button partyButton;
    private TextView balance;
    private LinearLayout bills;
    private EditText amount;

    @Override
    protected String screenKey() {
        return "money:" + kind;
    }

    @Override
    protected void onCreate(Bundle b) {
        kind = String.valueOf(getIntent().getStringExtra("kind"));
        super.onCreate(b);
        setTitle("receipt".equals(kind) ? "Receive Payment" : "supplier_payment".equals(kind) ? "Pay Supplier" : "New Expense");
        LinearLayout page = Ui.page(this);
        LinearLayout card = Ui.card(this);
        EditText category = null;
        if (!"expense".equals(kind)) {
            String pk = "receipt".equals(kind) ? "customer" : "supplier";
            partyButton = Ui.outlineButton(this, "Select " + pk + " ▸");
            partyButton.setOnClickListener(v -> Pick.party(this, pk, this::setParty));
            card.addView(partyButton);
            balance = Ui.text(this, "", 14, Ui.MUTED, false);
            card.addView(balance, Ui.lp(this, 6));
            bills = Ui.column(this);
            card.addView(bills, Ui.lp(this, 4));
        } else {
            category = Pick.field(this, card, "Category *", InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_CAP_SENTENCES);
            final EditText cat = category;
            StringBuilder known = new StringBuilder();
            for (Object c : Json.list(Local.engine(this).meta().get("expense_categories"))) {
                known.append(known.length() > 0 ? " · " : "").append(c);
            }
            if (known.length() > 0) {
                TextView hint = Ui.text(this, "Used before: " + known, 12, Ui.MUTED, false);
                hint.setOnClickListener(v -> {
                    String[] all = known.toString().split(" · ");
                    new AlertDialog.Builder(this).setItems(all, (d, w) -> cat.setText(all[w])).show();
                });
                card.addView(hint);
            }
        }
        amount = Pick.money(this, card, "Amount *");
        String pre = getIntent().getStringExtra("party");
        if (pre != null && partyButton != null) {
            setParty(pre, Local.engine(this).parties("receipt".equals(kind) ? "customer" : "supplier").get(pre));
        }
        EditText note = Pick.field(this, card, "Note", InputType.TYPE_CLASS_TEXT);
        page.addView(card);
        Button save = Ui.button(this, "SAVE", Ui.RED);
        final EditText cat = category;
        save.setOnClickListener(v -> {
            if (!save.isEnabled()) return;
            Map<String, Object> d = Json.of("amount", Pick.num(amount), "note", note.getText().toString().trim());
            if (cat != null) d.put("category", cat.getText().toString().trim());
            if (partyKey != null) d.put("party_id", Engine.ref(partyKey));
            save.setEnabled(false);                    // one tap = one entry
            try {
                Local.engine(this).record(kind, d);
                Sync.now(this);
                Ui.toast(this, "Saved. It goes to the computer by itself.");
                finish();
            } catch (Engine.Invalid e) {
                save.setEnabled(true);
                new AlertDialog.Builder(this).setTitle("Cannot save").setMessage(e.getMessage()).setPositiveButton("OK", null).show();
            }
        });
        page.addView(save, Ui.lp(this, 14));
    }

    private void setParty(String key, Map<String, Object> row) {
        partyKey = key;
        if (row == null) return;
        partyButton.setText(Json.txt(row.get("name")) + "  ▸");
        double bal = Json.num(row.get("balance"));
        if ("receipt".equals(kind) && bal < -0.004) {
            balance.setText("Customer Advance: " + Ui.money(-bal) + " (owes nothing)");
            balance.setTextColor(Ui.GREEN);
        } else {
            balance.setText(("receipt".equals(kind) ? "Customer owes: " : "We owe: ") + Ui.money(bal));
            balance.setTextColor("receipt".equals(kind) && bal > 0.004 ? Ui.RED : Ui.MUTED);
        }
        if (!"receipt".equals(kind)) return;
        bills.removeAllViews();
        java.util.List<Map<String, Object>> open = Local.engine(this).unpaidInvoices(key);
        if (open.isEmpty()) return;
        bills.addView(Ui.text(this, "Unpaid bills (money received is counted against the oldest bill first, "
                + "as on the computer). Tap a bill to receive its remaining amount.", 12, Ui.MUTED, false), Ui.lp(this, 6));
        for (Map<String, Object> inv : open) {
            LinearLayout r = Ui.row(this);
            double left = Json.num(inv.get("left"));
            String date = Json.txt(inv.get("date"));
            r.addView(Ui.text(this, Json.txt(inv.get("no")) + "  " + (date.length() >= 10 ? date.substring(0, 10) : date)
                    + "\nTotal " + Ui.money(Json.num(inv.get("total"))) + " · Paid " + Ui.money(Json.num(inv.get("settled")))
                    + " · Left " + Ui.money(left), 13, Ui.TEXT, false),
                    new LinearLayout.LayoutParams(0, android.view.ViewGroup.LayoutParams.WRAP_CONTENT, 1));
            String st = Json.txt(inv.get("pay_status"));
            r.addView(Ui.chip(this, st, DocActivity.statusColor(st)));
            r.setPadding(0, Ui.dp(this, 6), 0, Ui.dp(this, 6));
            r.setOnClickListener(v -> amount.setText(Pick.qty(left)));
            bills.addView(r);
        }
    }
}
