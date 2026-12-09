# Business Manager - User Manual (Roman Urdu)

## 1. Pehli dafa software kholna
1. Software kholein. **Registration** screen aayegi: Company Name, Address, Phone, Email, Logo, Login ID, Password likhein aur **Save & Continue** dabayen.
2. Ye information sirf aap ke computer par save hoti hai: **D:\BusinessManagerData** (agar D: drive na ho to C: mai). Poora data **encrypted** hota hai.
3. Uske baad har dafa **Login** screen aayegi. Ghalat ID ya password par "Invalid Login ID or Password" aata hai. 5 ghalat koshishon ke baad 5 minute ke liye lock ho jata hai.

> **Password kisi ko na batayen aur bhoolain nahi.** Password ke baghair data wapas nahi aa sakta.

## 2. Home screen
Upar date aur time, beech mai logo aur company ka naam, neeche 7 bade buttons:
Sale Invoice (F2) | Stock Purchase (F3) | Cash Recovery (F4) | Stock Report | Outstanding / Baqayajat | Sale Summary | Profit Loss Report.
Upar menu bar mai 6 menus hain: New Account, Sale/Purchase, Payments/Receipts, Account Transactions, Reports, Utilities.

## 3. Sab se pehle ye add karein (New Account menu)
- **Customers / Supplier:** Add New dabayen. ID computer khud banata hai. Opening Balance mai purana hisaab likhein (customer ka +ve = customer ne dene hain; supplier ka +ve = aap ne dene hain).
- **Products:** naam, category, #tags (jaise `#mobile #samsung`), sale price, opening stock, low-stock level. Mobile ke liye "Track IMEI" tick karein.
- **Company Information Edit:** naam, address, phone, logo badalna.

## 4. Sale Invoice (F2)
1. Customer: Walk-in pehle se select hai. Saved customer chunna ho to likhna shuru karein. Naya customer: **New Customer**.
2. Product search box mai naam, #tag, ID ya milta-julta spelling likhein, **Enter** dabayen ya list par double-click karein.
3. Table mai **Qty, Price, Discount** par click kar ke badal sakte hain. Stock se zyada qty par laal warning aati hai.
4. Neeche: invoice discount, **Paid now** (baqi udhaar ho jata hai, sirf saved customer ko), Grand Total.
5. **Show Profit / Loss** tick karein to is invoice ka nafa/nuqsan dikhta hai. Ye bill par print **nahi** hota.
6. **Note** mai likha hua bill ke neeche print hota hai.
7. **Save** ya **Save & Print (Ctrl+P)**. Print size: A4 ya 80mm. PDF khulta hai, wahan se printer chunein.

## 5. Stock Purchase (F3)
Supplier chunein, products add karein (ya **+ New Product**). **Purchase price har dafa khud type karni hoti hai** (khud nahi bharti). Paid now mai jo abhi diya wo likhein, baqi supplier ka udhaar ban jata hai. Save par stock khud barh jata hai.

## 6. Payments / Receipts menu
- **Cash Received from Customer** (home ka Cash Recovery): customer ka udhaar kam hota hai, receipt print hoti hai.
- **Payment to Supplier**, **Payment to Customer** (refund), **Expenses** (category, raqam, note).
- Sab cash book mai khud likha jata hai.

## 7. Returns (Sale/Purchase menu)
Customer/Supplier chunein, phir purana invoice/purchase chunein. Jitni qty wapas karni ho "Return Qty" mai likhein. Stock aur hisaab khud theek ho jata hai.

## 8. Account Transactions
**Cash Book** (date filter, opening/closing balance), **Balance Sheet**, **Vouchers** (list, print, naya banana).

## 9. Reports menu
Har report mai date filter, search, aur **Excel / CSV / Print-PDF** button hai.
Customer Transactions (customer chunein), Cash Received, Profit Loss, Invoice Wise Sale Summary, Stock Position (kam stock laal), Products Ledger (product chunein), All Customer Balance, Invoice Print, Products.
- **Invoice Print:** purana invoice chunein -> Print A4 / Print 80mm / **View-Edit** / **Cancel Invoice** (cancel par stock wapas aur hisaab theek ho jata hai).

## 10. Utilities
- **Backup:** *Backup Now* ya *USB / Other Folder*. "Automatic backup" tick ho to har dafa program band karne par khud backup banta hai.
- **Restore Backup:** backup file chunein. Restore se pehle purane data ki safety copy khud ban jati hai. Restore ke baad program band hota hai; dobara kholein aur **us waqt wala password** (jab backup bana tha) use karein.
- **Change Password / Username:** purana password chahiye.

## 11. Zaroori mashwaray
- Roz ya hafte mai backup **USB mai bhi** rakhein. Computer kharab ho jaye to D: drive ka data bhi ja sakta hai.
- Data folder (D:\BusinessManagerData) ko kabhi delete na karein.
- Naye computer par data le jane ke liye: purane computer ka backup file le jayen, naye computer par software khol kar Registration mai kuch bhi likhein, phir Utilities > Restore Backup.

---

## Naye features (update)

- **Login:** ab har dafa sirf Password poochta hai. Username yaad rehta hai ("Login with a different Login ID" se badal sakte hain).
- **Categories:** New Account > Categories mein nai category add/delete karein. Default: Mobile Phone, Accessories, Contagious, Disposable, Other.
- **Product banate waqt category zaroori hai.** Mobile Phone category mein Single ya Double IMEI chunna parta hai. Mobile ka stock sirf Stock Purchase se aata hai (IMEI ke saath).
- **IMEI qaidey:** sirf numbers, kam az kam 10 aur ziada se ziada 100 digits; double IMEI mein dono number alag hone chahiye.
- **Sale Invoice:** mobile bechte waqt IMEI dobara type karna parta hai; bill par IMEI chhapti hai. Enter dabane se window band nahi hoti.
- **Stock Purchase:** bill automatically Paid save hota hai.
- **Outstanding:** sirf customers ke baqayajat.
- **Utilities > Reset Database:** data chun kar mitayen. Wajah, current password aur 2 dafa tasdeeq zaroori. Mitane se pehle safety backup khud ban jata hai.

### Cash Recovery (naya)
Customer chunte hi uska pichle 1 mahine ka khata aur current balance khul jata hai. Nayi recovery likh kar **Save** ya **Save & Print Voucher** dabayein: balance kam ho jata hai aur khata dobara dikhta hai.

### Sale Invoice - kayi bill ek saath
Window ke upar Minimize/Maximize ke button hain. Minimize kar ke home se dobara **Sale Invoice** dabayein to naya bill khulta hai. Har bill ko khulte waqt apna number mil jata hai aur wahi number save hota hai. Agar koi bill bina save kiye band ho jaye to uska number agle naye bill ko (usi tarikh mein) mil jata hai.

### Software ka rabta
Front page par "Developed by Burhan Nexus, 03475093446, ziaullah.046@gmail.com" hamesha nazar aata hai (badla ya mitaya nahi ja sakta). Har bill/voucher par chhoti line: "To buy this software, contact: 03475093446".

## Installation aur Licence (naya)

**Install:** `BusinessManager-Setup.exe` chalayein. Wizard mein Next dabate jayein; Desktop aur Start Menu shortcut ke options pehle se tick hain. Install ke baad "Start Business Manager now" tick kar ke Finish karein. Software **Settings > Apps** mein se uninstall bhi hota hai (aap ka data D:\BusinessManagerData mehfooz rehta hai).

**7 din ka Free Trial:** naye computer par software pehli dafa khultay hi 7 din ka free trial khud shuru ho jata hai. Koi key nahi maangi jati aur tamam features khulay hotay hain. Dobara install karnay, data folder mitanay ya Windows ki tareekh peechay karnay se naya trial nahi milta.

**Activation:** **Utilities > License Activation** kholein. Wahan licence ka status (Free Trial - Active / Trial Expired / Lifetime Activated) aur "Machine Code" nazar aata hai. Ye code Burhan Nexus (03475093446) ko bhejein. Wahan se aap ko License Key milegi; usay paste kar ke Activate dabayein. Key sirf usi computer par chalti hai. Trial khatam honay par software khultay hi yehi activation screen aati hai; aap ka data waisa hi mehfooz rehta hai.

**Owner ke liye (key banana):** `KeyGenerator.exe` (GitHub Actions ke artifact `KeyGenerator` mein) aur `license_private.key` ek hi folder mein rakhein. Customer ka Machine Code paste karein, muddat chunein, Generate dabayein, aur Key customer ko bhej dein. `license_private.key` kisi ko na dein aur 2 jagah backup rakhein; ye kho gayi to nayi keys nahi ban sakengi.

## Printer Settings (naya)
**Utilities > Printer Settings** mein:
- **Thermal printer** chunein (receipt ke liye) aur **A4 printer** chunein (invoice/voucher ke liye). "Windows default printer" chunne se bill seedha print hota hai, PDF window nahi khulti. "Ask every time" chunne se pehle jaisa PDF khulta hai.
- **Thermal paper width:** 80 mm ya 58 mm roll.
- **Sale invoice prints as:** Thermal ya A4 (Sale Invoice window mein har bill par badal bhi sakte hain).
- **Test Print** se printer jaanch lein. Printer ka driver pehle Windows mein install hona chahiye, phir **Refresh Printers** dabayein.
Agar seedha print na ho sake to bill PDF mein khul jata hai, bill zaya nahi hota.

## IMEI Search, Daily Closing, Home cards (naya)
- **Reports > IMEI Search / History:** IMEI ke 3+ digits likh kar Enter dabayein. Phone kis se kharida, kab bika, kis customer ko, kis rate par, sab nazar aata hai (warranty ya complaint ke liye).
- **Reports > Daily Closing:** har din ke bills, sale, cash in/out, kharche aur net cash. Ek din ke liye From aur To mein wohi tarikh rakhein.
- **Home page cards:** aaj ki sale, cash in hand, customers ke baqayajat, low-stock items aur stock mein phones. Ye har 20 second mein khud update hote hain.

## Qist, Repair, Labels, WhatsApp, Backup (naya)

**Installments (Qist)** - Sale/Purchase menu:
- *New Plan:* customer chunein, raqam (poora baqaya ya kisi bill ka credit), kitni qist aur pehli tarikh likhein. Neeche schedule dikhta hai.
- Customer jab bhi **Cash Recovery** mein paisay deta hai to wo khud sab se purani qist mein jama ho jate hain. Alag se kuch karna nahi.
- *View Schedule* se har qist ka haal (Paid / LATE / Pending). Qist late ho to surkh rang.
- Reports > **Qist Due List** mein sab ki baqi qistein, kitni late. Home par "Qist Overdue" card bhi hai.

**Repair Jobs** - Sale/Purchase menu: phone repair ke liye job banayein (naam, phone, model, kharabi, andaza, advance), **Print Slip** se parchi. Status: Received, In repair, Ready. **Deliver** par final charges, parts ki qeemat aur wasool hone wali raqam likhein. Advance aur payment cash book mein jate hain; delivered jobs ka munafa Profit Loss Report mein "Repair income" ke taur par aata hai. Job cancel karne par advance wapas ho jata hai.

**Barcode / Price Labels** - Reports menu: products chunein, har ke labels ki tadad likhein, A4 sticker sheet ya label printer roll (50x30 mm) chunein. Product mein "Barcode" bhar sakte hain, warna 6 digit ID barcode banta hai. Scanner se barcode scan karne par Sale Invoice mein product khud mil jata hai.

**Price List** - Reports menu: category wise rate list, Print / PDF ya Excel mein.

**WhatsApp Reminder:** Outstanding, Qist Due List, Cash Recovery aur Qist screens mein "WhatsApp Reminder" dabayein: WhatsApp khulta hai aur message pehle se likha hota hai (customer ka phone number save hona chahiye). Bas Send dabana hai. Repair jobs mein "Phone Ready" ka message bhi hai.

**Staff accounts / Audit Log / Excel import / Warranty:** Utilities > Staff Accounts (owner), Utilities > Audit Log (kisne kya badla), New Account > Import from Excel, aur product mein "Warranty" (bill par chhapti hai, IMEI Search mein bhi dikhti hai).

**Backup:** ab software chalte huye bhi har 2 ghante baad (agar data badla ho) khud backup banata hai, aur band hone par bhi. Utilities > Backup mein **Check Latest Backup** se jaanch, aur **USB drives found** se USB chun kar har backup ki copy USB mein bhi. Home par "Last Backup" card 2 din se purana ho to surkh ho jata hai.

## Dashboard (naya)
Menu bar mein ab sirf **Home** hai. Dashboard Home ke 8 rangeen buttons mein **8. Dashboard** (Profit Loss ke saath) hai; F5 dabane se bhi khulta hai. Agar 90 second tak koi kaam na ho (mouse/keyboard) to software khud Dashboard khula chhor deta hai (koi window khuli ho to nahi chhedta).

Dashboard mein: upar logo aur dukan ki maloomat; aaj/mahine ki sale, phones, low stock, qist, repairs, cash aur baqayajat ke cards; **Daily, Weekly, Monthly, Yearly sale ke graph**; neeche **Profit / Loss graph** (hara = munafa, surkh = nuqsan); sab se ziada bikne wali cheezein, kam stock aur qist due ki list; dayein taraf ghari aur calendar. Sab se neeche "Developed by Burhan Nexus, mobile aur email" hamesha nazar aata hai (sirf label hai, badla ya mitaya nahi ja sakta).
Staff ko cash, baqayajat, munafa aur profit graph nazar nahi aate.

## Stock Purchase: purani price khud aa jati hai
Jab purchase mein koi product add karein to uski pichli (saved) purchase price Price wale khanay mein khud aa jati hai (halka hara rang).
Quantity likh kar Enter dabayein, cursor Price par aaye ga: purani price edit ho sakti hai, mita kar nayi price likh dein.
Purchase save hone par nayi price product mein update ho jati hai (pehle ki tarah). Jis product ki price kabhi save nahi hui, uska khana peela rahta hai aur price likhni parti hai.

## Naya Home page aur Cash in Hand
- Home par 8 rangeen buttons (nila, hara, jamni, narangi, firozi, gulabi, lime, indigo) tasveer, number aur gol teer ke saath; upar banner mein logo, dukan ka naam, tareekh aur ghari; neeche aaj ke numbers aur Developed by wali patti.
- **Cash in Hand badalna (sirf Admin):** Home ke neeche "Cash in Hand" wale khane par click karein, asal ginti ki raqam likhein, Admin ka password dein aur Save karein. Farq Cash Book mein "Cash adjustment" ki line ban kar likha jata hai (purani entries nahi badalti) aur Audit Log mein bhi aata hai.
- Staff ko Cash in Hand, baqayajat ke totals aur backup ki maloomat nazar nahi aati, aur wo ise badal nahi sakte.

## Sale Invoice: Select from list
Product search wale khanay ke saath **Select from list** button (ya F6) hai. Is se poori inventory ki list khulti hai: ID, product, category, stock mein maujood quantity aur sale price. Admin ko saath mein **Last purchase price** aur **Average cost** bhi nazar aati hai (staff ko purchase price nahi dikhti). Upar search box se dhoondein, Up/Down se chunein, Enter ya double-click se product invoice mein pehle ki tarah add ho jata hai (cursor Quantity par jata hai; phone ho to IMEI poochta hai).

## Sale Invoice: pichla sold rate
Agar customer (walk-in nahi) pehle bhi wahi product khareed chuka ho to Sale Invoice ke neeche, Profit/Loss ke niche peeli patti mein us product ka **previous sold rate** nazar aata hai (quantity, discount, tareekh aur bill number ke saath). Ye har product ke liye alag likha aata hai aur customer badalne par khud badal jata hai. Cancel kiye hue bills shamil nahi hote.

## Low Stock list
- **Low Stock:** Home ke neeche "Low-stock Items" wale khane par click karein to sirf wahi products ki list khulti hai jo khatam ho chuke hain (OUT OF STOCK) ya kam reh gaye hain (LOW STOCK). Khatam wale sab se upar, surkh rang mein. Is list mein cost ya purchase price nahi hoti, is liye staff bhi dekh sakta hai. Low-stock ki hadd har product mein "Low-stock level" se tay hoti hai.

## Barcode: Generate, Scan, Print
- **Generate Barcode:** Product ke Add/Edit form mein Barcode ke khanay ke saath **Generate Barcode** button hai. Ye 8 numbers ka chhota random barcode khud bana deta hai (kam az kam 5, zyada se zyada 10 numbers) jo kisi doosre product ke paas nahi hota, yani har product ka apna barcode. Purana barcode ho to badalne se pehle poochta hai. Barcode Save dabane par hi mehfooz hota hai.
- **Scan / Read:** barcode scanner keyboard ki tarah kaam karta hai. Sale Invoice, Products aur Labels ke search khanay mein barcode scan karein, product khud mil jata hai (Sale Invoice mein Enter se add).
- **Print Barcode:** Products window mein product chun kar **Print Barcode** dabayein. Agar us ka barcode nahi hai to wo bana kar pooch leta hai. Phir do tareeqay:
  - **Barcode printer:** kitne barcode chahiye wo likhein, label printer par chhapte hain.
  - **A4 page:** "ek page par kitne barcodes" aur "kitne pages" likhein. Software khud qataron aur columns ka hisaab laga kar page bana deta hai (jaise 21 per page = 3 x 7, 12 per page = 2 x 6).

## Android app - "Burhan Nexus – Business Companion"
Phone par Outstanding dekhne aur payment reminder bhejne ke liye. Data computer se aap ke apne Wi-Fi par aata hai; internet par kuch nahi jata.

**Pehli dafa (ek hi martaba):**
1. GitHub > Actions > "Build Android Companion app (APK)" se `BurhanNexusCompanion-apk` download kar ke phone par install karein. Purani "Burhan Reminder" app uninstall kar dein.
2. Computer par **Utilities > Mobile App (Android)** kholein, "Allow the Android app to connect" par tick lagayein, phir **Pair a new phone** dabayein. 6 hindson ka code aata hai (5 minute ke liye).
3. Phone aur computer ek hi Wi-Fi par hon. App kholein > **Pair with computer**. App computer ko khud dhoond leti hai (IP likhne ki zaroorat nahi); code likh kar **PAIR** dabayein.

**Rozana:**
- App khultay hi aur har minute khud sync hoti hai, aur Wi-Fi wapas aatay hi bhi. **SYNC NOW** se foran. "Last Sync" waqt nazar aata hai.
- Computer band ho ya Wi-Fi na ho to **OFFLINE** likha aata hai aur pichhli sync ka data waisa hi rehta hai.
- **Dashboard:** Total Outstanding, Customers with Outstanding, Today's Recoveries, Overdue Payments.
- **Outstanding Customers:** naam ya mobile se search, sort, kam-az-kam raqam aur "Overdue only" filter. Customer par tap se poora ledger aur payment history.
- **Overdue** woh hai jis ki qist late ho ya jis ne 30 din se kuch ada na kiya ho.
- **SEND PAYMENT REMINDER:** phone ki apni SMS app khulti hai, number aur message pehle se likha hota hai; Send aap khud dabatay hain. **Send SMS Reminders** se kai customers chun kar ek ke baad ek.
- Computer ka software khula aur login hona zaroori hai. Phone hatana ho to Mobile App screen mein "Remove Selected Phone".

## Outstanding SMS Template Settings
- **Kahan:** Utilities > Outstanding SMS Template Settings (computer), ya app mein SMS Template Settings. Dono jagah ek hi message hota hai.
- Jahan customer ki baqaya raqam aani ho wahan **chaar sitaray \*\*\*\*** likhein (ya `(****)`). Har customer ko us ki apni raqam jati hai, jaise 12,500.
- **Save Template**, **Preview Message**, **Restore Default Template**. Sitaray na hon to save nahi hota.
- Agar ek device par purana message khula ho aur doosri par naya save ho chuka ho, to purana naye ko mita nahi sakta; naya message load ho jata hai.
- **Business and payment details** (Business Name, Contact, Account Name, Easypaisa, JazzCash, Other) har karobar ke apne hain; default message inhi se banta hai.

## Mobile phones: Type, RAM, Storage aur Phones in Stock
- **Product form** (New Product / Stock Purchase ka naya product) aur **Purchase 2nd Hand Phone** mein: **Mobile Type** (Smartphone ya Keypad / Simple Mobile), **RAM (GB)** aur **Storage (GB)**. Sirf number likhein (8, 256); GB software khud lagata hai.
- Smartphone ke liye RAM aur Storage zaroori hain. Keypad chunein to dono khanay chhup jatay hain.
- Brand aur Condition (New / Used) bhi product ke saath mehfooz hotay hain. Puranay products baghair in maloomat ke waisay hi chaltay hain.
- **Phones in Stock:** Home par "Phones in Stock" par click karein (ya Sale/Purchase menu). Har phone ki alag line: Brand, Model, Type, RAM, Storage, Condition, IMEI, Purchase Price (sirf owner), Selling Price, Status. Search (brand, model, IMEI), filter (New/Used, type, RAM, storage) aur sort (purchase / selling price). Bika hua phone list se khud nikal jata hai.
- Naya version pehli dafa khulne par database ki ek copy `backups` folder mein `before-update-...` ke naam se rakh leta hai.

## Professional Blue look, toolbar aur screen ke mutabiq windows
- **Rang:** saaf halka-grey background, safed cards, gehra neela (navy) toolbar aur footer, neele buttons. Success/munafa hara, warning/baqaya peela, nuqsaan surkh. Koi gradient ya design pattern nahi, sab flat aur saaf.
- **Toolbar:** sidebar hata kar upar wapas toolbar hai: Home, New Account, Sale/Purchase, Payments/Receipts, Account Transactions, Reports, Utilities (naam aur shortcuts wahi). Dashboard Home ke 8 buttons mein se ek hai aur F5 se bhi khulta hai.
- **Windows ka size:** main window screen ke mutabiq khulti hai, aur har dialog/window screen se bari nahi khulti (zyada se zyada screen ka 92%) aur screen ke andar hi rehti hai. Chhoti screen par Home page scroll hota hai.
- **Dashboard:** Today's Revenue, Total Sales, Total Purchases, Net Profit, Total Expenses (is mahine ke), Receivables, Payables, Available Stock, baqi numbers, graphs, Recent Transactions, Low Stock Alerts, Top Selling aur Qist list. Staff ko cost/profit/cash ke numbers nazar nahi aate.
- Print hone wale bills/reports ka design nahi badla.

## Window ke mutabiq Dashboard aur yaksan Home buttons
- Maximize / restore / window ka size badalnay par Dashboard aur Home page khud apni jagah dobara set ho jatay hain; ab **sideways (horizontal) scroll nahi** hota. Sirf upar-neechay scroll hota hai.
- Clock aur Calendar poori tarah nazar aatay hain (window bari ho to side mein, chhoti ho to cards ke upar).
- Cards, graphs aur lists window ki chorai ke hisab se 4/3/2/1 columns mein aajati hain; graphs usi chorai par dobara banti hain.
- Home ke 8 buttons ab bilkul ek jaisay hain: same height, same icon aur font size, barabar chorai. Click karnay par wohi kaam hota hai jo pehle hota tha.

## Purchase 2nd Hand Phone (naya)
- **Kahan:** Home screen ke neechay wali patti mein **Purchase 2nd Hand Phone** par click karein, ya **Sale/Purchase > Purchase 2nd Hand Phone**. Sirf owner khol sakta hai.
- **Form:** Customer Name, CNIC, Address, Mobile; phir Mobile Model, Model Number, IMEI 1, IMEI 2; phir Purchase Price, **Sale Price** aur Purchase Date (aaj ki tareekh khud aati hai, badal sakte hain).
- **IMEI 1 zaroori hai, IMEI 2 ikhtiyari.** Sirf ek IMEI likh kar bhi save ho jata hai.
- **Save ke baad:** phone seedha **Phones in Stock** mein aa jata hai, qeemat Cash in Hand se nikalti hai, aur seller ki maloomat record ke saath mehfooz hoti hain.
- **Bechna:** aam **Sale Invoice** par phone ka naam ya IMEI likhein. Sale price khud aati hai aur profit/loss usi phone ki apni purchase price se nikalta hai.
- **Duplicate IMEI:** jo phone stock mein maojood ho woh dobara add nahi hota. Jo phone aap pehle bech chukay hon woh wapas khareeda ja sakta hai.
- **History:** **Sale/Purchase > 2nd Hand Phone Purchase History** (ya form ka "Purchase History" button). Seller, model, IMEI, qeemat, tareekh aur status (In stock / Sold) nazar aata hai; "View Details" se poori tafseel.

## Cash Loan (naya)
- **Kahan:** **Utilities > Cash Loan**. Sirf owner.
- **New Cash Loan:** Person Name, CNIC, Mobile, Address, Loan Amount, Loan Date, Remarks. Raqam Cash in Hand se nikalti hai aur Outstanding mein jama hoti hai.
- **Ek hi shakhs ko kai loan:** same CNIC (ya same naam aur mobile) ho to sab loan ek hi khatay mein aatay hain.
- **Receive Repayment:** shakhs chun kar wapas aayi raqam likhein. Thori raqam bhi le sakte hain; baqi khud nikalta hai. Baqi se zyada raqam qabool nahi hoti.
- **History:** har loan aur har wapsi tareekh aur baqi ke saath.
- **Outstanding:** list mein "Customer" aur "Cash Loan" alag alag likhay aatay hain, dono ka alag total aur phir ek majmooi total. Koi raqam do dafa nahi ginti.

## Outstanding ka naam aur naye rang
- "Outstanding / Baqayajat" ab har jagah sirf **Outstanding** hai.
- Home aur Dashboard par naya colour theme: dark navy menu, safaid/halka grey background, aur har qisam ki maloomat ka apna rang (sabz = sale/profit, sunehra = cash, surkh = wajib-ul-ada raqam, naranji = low stock, cyan/purple = maloomat). Layout aur buttons ki jagah wohi hai.

## Purchase Rate edit, Phones in Stock edit/delete, Low Stock aur app ke naye hissay
- **Purchase Rate:** Products > Edit mein ab **Purchase Rate** badla ja sakta hai (sirf owner). Naya rate stock ki qeemat, aglay sale ke profit aur aglay purchase ke suggested price mein lagta hai. Pehle ke invoices, purchases aur un ka profit bilkul nahi badalte.
- **Phones in Stock > Edit:** Brand, Model, Type, RAM, Storage, Condition, IMEI 1/2, Purchase Rate aur Selling Price theek karein. Agar isi model ke aur phones bhi hain to sirf yeh phone apni alag line mein chala jata hai, baqi waisay hi rehte hain.
- **Phones in Stock > Delete:** tasdeeq aur wajah likhne ke baad phone stock se nikal jata hai (galti se entry, gum ya kharab). Paisa nahi hilta; record stock ledger aur audit log mein rehta hai. Supplier ko wapas karna ho to **Purchase Return** use karein.
- **Low Stock:** mobile phones ab kabhi Low Stock mein nahi aate (0 ya 1 phone bhi ho). Accessories waghera apni had ke mutabiq aate rehte hain.
- **Android app (version 2.1):** home par naya "Business" hissa: Stock Position, Mobile in Hand, Sales Overview, Purchase Overview, Financial Overview, Recent Activity. Har page par "Refresh / Sync now" aur aakhri sync ka waqt; computer na mile to **OFFLINE** likha aata hai aur pichhle figures dikhte hain. Computer par naya Business Manager aur phone par nayi app dono install karein.

## Product aur 2nd Hand Phone ki windows (naya layout)
- **Purchase 2nd Hand Phone**, **New Product** aur **Edit Product** ab do column mein hain: baen taraf seller/product ki maloomat, daen taraf phone/qeemat ki maloomat.
- **Save / Cancel (ya Close)** hamesha neechay nazar aate hain. Screen chhoti ho to sirf beech ka hissa upar-neechay scroll hota hai.
- Category ya Mobile Type badalne par window ka size aur jagah nahi badalti.
- **Esc** dabane se ab yeh windows band nahi hoti (likha hua data zaya nahi hota). Band karne ke liye Cancel/Close ya X dabayein.
- Product window mein **Enter** ab agle khane par le jata hai, seedha Save nahi karta (barcode scan ke baad bhi). Save ke liye Save button dabayein.

## Stock Purchase: Select from List, Remove buttons aur headings
- **Stock Purchase** mein search box ke saath **Select from List** button hai (shortcut **F6**), "+ New Product" se pehle. Poori product list khulti hai; naam, barcode, #tag, ID ya category se search karein, phir Enter ya double-click. Product usi tarah add hota hai jaise search se (phone ho to IMEI, purchase price khud, quantity). Naya product nahi banta.
- **Remove** buttons ab har jagah ek hi halka laal rang ke hain aur poora lafz "Remove" nazar aata hai (Sale Invoice, Stock Purchase, Labels, Mobile App).
- Stock Purchase, Sale Invoice aur Return ki tables mein har column heading (jaise "Quantity Purchase") poori nazar aati hai.

## Android App 3.0 – Apna database, khud-ba-khud sync (dono taraf)

- Mobile app ab apna alag database rakhti hai. Sale, Sale Return, Purchase, Purchase Return, Receive Payment, Pay Supplier, Expense, naya Customer/Supplier – sab phone par ban sakte hain, **Wi-Fi ke baghair bhi**.
- Upar ☰ (menu) se tamam hissay khulte hain: Dashboard, Sale, Purchase, Stock, Accounts, Reports, Messages, Settings.
- Top bar ke neeche status likha hota hai:
  - "Connected – Auto Sync Active" – computer se juda hua, sab khud chal raha hai
  - "Offline Mode – Changes Saved Locally" – Wi-Fi nahi, entries phone par mehfooz hain
  - "Synchronizing Data..." / "Sync Completed" / "Sync Retry Pending"
- Koi "Sync" button dabana zaroori nahi: app khuli ho to har 30 second, nayi entry ke foran baad, Wi-Fi wapas aate hi, aur app band ho to bhi har 15 minute sync hoti hai. Har entry ki manzoori ki zaroorat nahi.
- Phone ke bill number alag hote hain: pehla phone MB1-00001, MB1-00002…, doosra phone MB2-… Computer ke INV- number waise hi chalte hain.
- **Pehli sale se pehle** ek dafa phone ko computer ke sath (same Wi-Fi) sync hone dein – is se phone ko apni number series milti hai.
- Agar phone aur computer dono ne aakhri piece bech diya to dono sale qaim rehti hain aur stock minus mein dikhata hai (warning ke sath). Agar **ek hi IMEI** dono jagah bik gaya to phone wali entry roki jati hai: Computer par *Mobile App* window mein "Phone entries needing attention" mein nazar aati hai – dekh kar "Dismiss" karein. Phone par bhi menu > Sync & Conflicts mein nazar aati hai.

## Android 3.1 – Sale ki payment (Full / Partial / Credit)

- Nayi Sale par "Payment" ke teen button hain: **Full Payment**, **Partial**, **Credit**. Bill khud se Paid nahi hota.
  - Saved customer: shuru mein **Credit** (Unpaid). Poori raqam li to Full Payment, kuch li to Partial aur raqam likhein.
  - Walk-in customer: sirf **Full Payment** (bilkul computer ki tarah). Udhaar ke liye customer ka naam chunein.
- Bill par saaf likha hota hai: Total, Paid, Remaining aur Status – **Paid** (hara), **Partially Paid** (narangi), **Unpaid** (laal).
- **Receive Payment**: customer chunein to us ke baqi bill nazar aate hain; bill par tap karein to us ki baqi raqam khud likh jati hai. Raqam customer ke khaate mein jama hoti hai aur sab se **purane** baqi bill par lagti hai (computer bhi yahi karta hai). Jitna customer ka baqaya hai us se zyada raqam qabool nahi hoti.
- SAVE do dafa dabane se entry do dafa nahi banti.
- Computer par **Invoice Print** list mein bhi ab har bill ka Paid, Balance aur Status (Paid / Partially Paid / Unpaid / Cancelled) isi hisaab se nazar aata hai.

## Customer ka Baqaya aur Advance (Windows + Android 3.2)

- **Bill par "@ qeemat" nahi**: printed bill (thermal) par item ka sirf naam aata hai; qeemat Amount mein shamil hai. A4 bill pehle jaisa hai.
- **Customer dhoondhna**: customer ke dropdown ke saath **Search** button hai (New Customer se pehle). Us window mein naam, mobile number ya customer ID likhein; list likhte hi chhot jati hai. Jo customer chahiye us par double-click ya Enter karein.
- **Neeche ka khulasa** (sale screen ke neeche): bayein taraf **Previous Balance** (purana baqaya), **Current Amount** (is bill ki raqam, discount ke baad) aur **Net Balance** (dono ka jorr). Daayein taraf Sub Total, Discount, GRAND TOTAL, **Paid Amount** (jo us ne diya) aur **Remaining Balance** (Net Balance minus Paid Amount = customer ka ab ka baqaya; laal = wo dene hain, hara = Advance). Previous Balance customer chunte hi nazar aata hai. Walk-in ke liye kuch nahi.
- **Zyada raqam di** (bill 280, diye 300, purana baqaya nahi): Paid Amount mein 300 likhein. Remaining Balance "20.00 (Advance)" hara dikhata hai; neeche likha hota hai ke yeh 20 agle bill ke liye Advance ban gaye.
  - agar customer ka purana baqaya hai to extra pehle us baqaye se kat jata hai, aur note mein likha aata hai.
  - baqaya nahi to extra us ka **Advance** ban jata hai.
- **Agla bill**: Advance khud lag jata hai ("Advance applied" hara, phir "Payable after advance"). Advance bill se bara ho to baqi advance agle bill ke liye mehfooz rehta hai.
- Bill cancel ya edit karein to us bill ka advance ka asar khud wapas ho jata hai.
- Reports: Outstanding aur All Customer Balance mein **Due** (laal) aur **Advance** (hara) alag column; total = Due − Advance (Net). Customer Transactions mein har line par likha hota hai: New Sale, Payment at sale, Customer Advance Created, Advance Applied, Payment Received…; balance "… Due" ya "… Advance".
- Walk-in pehle jaisa: sirf poori payment, koi advance nahi.
