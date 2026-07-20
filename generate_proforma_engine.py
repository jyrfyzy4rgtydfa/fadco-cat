import os
import pandas as pd

# 1. Configuration parameters
excel_file = 'products.xlsx' 
images_folder = 'images' 

try:
    df = pd.read_excel(excel_file)
except Exception as e:
    print(f"Erreur de lecture du fichier Excel : {e}")
    exit()

# Cleaning up space parameters from columns
df.columns = [col.strip() for col in df.columns]

# Automated image file search module factoring suffixes (_1, _2) and structural names
def find_local_image(sku):
    if not isinstance(sku, str):
        sku = str(sku)
    sku = sku.strip().lower()
    
    if os.path.exists(images_folder):
        all_files = os.listdir(images_folder)
    else:
        all_files = []
        
    search_patterns = [f"{sku}_1", f"{sku}_2", sku]
    extensions = ['.jpg', '.jpeg', '.png', '.webp', '.PNG', '.JPG']
    
    for pattern in search_patterns:
        for file_name in all_files:
            name_without_ext, ext = os.path.splitext(file_name)
            if name_without_ext.lower() == pattern and ext.lower() in extensions:
                return os.path.join(images_folder, file_name)
                
    return 'https://placehold.co/400x400?text=Photo+Manquante'

categories = ['Sanitaire', 'Carrelage', 'Plomberie', 'Robinetterie']
html_pages = []

# Editorial Catalog Cover View Template
cover_html = """
<div class="cover no-print">
    <div class="cover-subtitle">FADCO COMPANY</div>
    <h1 class="cover-title">Sanitaire &amp;<br>Carrelage</h1>
    <div class="cover-divider"></div>
    <p class="cover-description">
        Sélectionnez vos articles pour générer instantanément votre facture proforma officielle Fadco Company.
    </p>
    <div class="cover-footer">Édition 2026</div>
</div>
"""
html_pages.append(cover_html)

# Core layout loops constructing 2x2 grids for clean page parsing
for cat in categories:
    cat_df = df[df['Category'].astype(str).str.lower() == cat.lower()]
    if cat_df.empty:
        continue
    
    products_list = cat_df.to_dict('records')
    chunk_size = 4
    chunks = [products_list[i:i + chunk_size] for i in range(0, len(products_list), chunk_size)]
    
    for page_idx, chunk in enumerate(chunks):
        page_num = f"{cat} - Page {page_idx + 1}"
        page_html = f"""
        <div class="page-break container-section no-print">
            <div class="header-section">
                <span class="section-label">{page_num}</span>
                <h2 class="section-title">{cat.upper()}</h2>
            </div>
            <div class="product-table">
        """
        
        for i in range(0, len(chunk), 2):
            row_items = chunk[i:i+2]
            page_html += '<div class="product-row">'
            
            for item in row_items:
                name = str(item.get('Name', 'Produit')).replace("'", "\\'")
                sku = str(item.get('SKU', 'N/A'))
                desc = str(item.get('Description', ''))
                price = item.get('Price', 0)
                
                try:
                    formatted_price = f"{int(price):,}".replace(",", " ")
                except:
                    formatted_price = str(price)
                
                img_path = find_local_image(sku)
                
                page_html += f"""
                <div class="product-card">
                    <div class="product-image-box">
                        <img src="{img_path}" alt="{name}" onerror="this.src='https://placehold.co/400x400?text=Photo+Manquante'"/>
                    </div>
                    <div class="product-meta">
                        <h3 class="product-title">{name}</h3>
                        <div class="product-sku">Réf: {sku}</div>
                        <div class="product-desc">{desc}</div>
                        <div class="product-price-row">
                            <div class="product-price" data-raw-price="{int(price)}">{formatted_price} FCFA</div>
                            <div class="product-action">
                                <button class="btn-add-cart" onclick="addToProforma('{sku}', '{name}', {int(price)}, this)">+ Ajouter</button>
                                <a href="https://wa.me/2250170858208?text=Bonjour%20Fadco,%20je%20souhaite%20discuter%20directement%20du%20produit%20{name}%20(R%C3%A9f:%20{sku})" target="_blank" class="btn-direct-chat" title="Discuter sur WhatsApp">💬 Chat</a>
                            </div>
                        </div>
                    </div>
                </div>
                """
            if len(row_items) == 1:
                page_html += '<div class="product-card" style="visibility: hidden;"></div>'
            page_html += '</div>'
        page_html += '</div></div>'
        html_pages.append(page_html)

# Global interface framework containing floating panel summaries, close macros, and official invoice views
cart_and_invoice_html = """
<!-- Barre de sélection flottante -->
<div class="cart-floating-bar no-print" id="cartBar">
    <div class="cart-bar-inner">
        <div><strong id="cartCount">0</strong> article(s) sélectionné(s)</div>
        <button class="btn-generate-proforma" onclick="openProformaNewWindow()">📄 Générer la Proforma Fadco</button>
    </div>
</div>

<!-- FACTURE PROFORMA OFFICIELLE FADCO -->
<div id="proformaInvoiceView" class="proforma-invoice-container unique-print">
    
    <button class="no-print btn-top-close" onclick="hideProformaView()">✕ Fermer</button>

    <div class="invoice-header">
        <div class="invoice-header-left">
            <div class="fadco-logo-txt">Fadco <span>company</span></div>
            <div class="fadco-legal-top">
                CC No 9104617E<br>
                Régime réel d'imposition: Réel Normal<br>
                Centre des Moyennes Entreprises Abidjan sud II<br>
                RC No CI-ABJ-1991-B-158 551
            </div>
        </div>
        <div class="invoice-header-right">
            <div class="document-title-badge">DOCUMENT PROFORMA</div>
            <p style="margin: 10px 0 0 0; font-size: 10pt;"><strong>Date:</strong> <span id="invoiceDate"></span></p>
            <p style="margin: 3px 0 0 0; font-size: 10pt;"><strong>Client:</strong> Client Provisoire</p>
        </div>
    </div>

    <table class="invoice-items-table">
        <thead>
            <tr>
                <th style="width: 15%;">CODE</th>
                <th style="width: 50%;">DESIGNATION</th>
                <th style="text-align: right; width: 15%;">PU NET HT</th>
                <th style="text-align: center; width: 8%;">QUANT</th>
                <th style="text-align: right; width: 12%;">TOTAL HT</th>
            </tr>
        </thead>
        <tbody id="invoiceTableBody"></tbody>
    </table>

    <div class="invoice-summary-layout">
        <table class="invoice-totals-table">
            <tr>
                <td>TOTAL HT</td>
                <td id="invoiceTotalHT">0 FCFA</td>
            </tr>
            <tr>
                <td>TOTAL TVA (18%)</td>
                <td id="invoiceTotalTVA">0 FCFA</td>
            </tr>
            <tr class="final-ttc-row">
                <td>TOTAL TTC</td>
                <td id="invoiceTotalTTC">0 FCFA</td>
            </tr>
        </table>
    </div>
    
    <div class="validity-notice">
        Cette offre est valable pour 15 jours<br>
        <span style="font-size:8pt; color:#8c8275;">Timbre payé sur état - Autorisation no 138 du 19/03/99</span>
    </div>

    <div class="fadco-official-footer">
        S.A. au capital de 1 000 000 000 FCFA - Abidjan, Treichville VGE - face SOLIBRA - 01 B.P 7205 ABIDJAN COTE D'IVOIRE<br>
        Tél.: (225) 27.21.75.73.55 / 27.21.24.62.33 - Fax: (225) 27.21.75.73.58 - SGCI: C1008 01111 011155279196 56<br>
        Site web: fadcocompany.com - Facebook/Fadcocompany - E-mail: commercial@fadcocompany.com / carrelage@fadcocompany.com
    </div>

    <div class="invoice-footer-actions no-print">
        <button class="btn-back" onclick="hideProformaView()">↩ Retour au Catalogue</button>
        <button class="btn-print" onclick="window.print()">🖨️ Imprimer / Enregistrer PDF</button>
        <button class="btn-whatsapp" onclick="sendProformaToWhatsApp()">💬 Envoyer la Proforma par WhatsApp</button>
    </div>
</div>
"""

css_styles = """
<style>
    @page { size: A4; margin: 15mm; background-color: #f7f4ef; }
    * { box-sizing: border-box; }
    body { margin-left:50px; padding: 0; font-family: 'Helvetica Neue', Arial, sans-serif; color: #2c2a29; background-color: #f7f4ef; }
    
    .cover { height: 100vh; padding: 40mm 20mm; color: #f7f4ef; background-color: #4b6b94; position: relative; }
    .cover-subtitle { font-size: 52pt; letter-spacing: 5px; text-transform: uppercase; color: #c4b5a3; margin-bottom: 20px; }
    .cover-title { font-family: 'Georgia', serif; font-size: 56pt; margin: 0 0 30px 0; }
    .cover-divider { width: 80px; height: 1px; background-color: #c4b5a3; margin-bottom: 40px; }
    .cover-description { font-size: 11pt; max-width: 380px; color: #d1c9bf; }
    .cover-footer { position: absolute; bottom: 20mm; left: 20mm; font-size: 9pt; color: #a3998e; text-transform: uppercase; }
    
    .page-break { page-break-before: always; }
    .header-section { margin-bottom: 25px; border-bottom: 1px solid #e3ded5; padding-bottom: 15px; }
    .section-label { font-size: 8pt; letter-spacing: 3px; text-transform: uppercase; color: #a18e78; display: block; }
    .section-title { font-family: 'Georgia', serif; font-size: 24pt; color: #4b6b94; margin: 0; }
    
    .product-table { display: table; width: 100%; border-spacing: 0 30px; }
    .product-row { display: table-row; }
    .product-card { display: table-cell; width: 50%; padding-right: 15px; vertical-align: top; page-break-inside: avoid; }
    .product-card:last-child { padding-right: 0; padding-left: 15px; }
    
    .product-image-box { background-color: #FFFFFF; width: 50%; aspect-ratio: 1 / 1; border-radius: 4px; margin-left: 80px; overflow: hidden; border: 1px solid #e3ded5; }
    .product-image-box img { width: 100%; height: 100%; object-fit: contain; }
    .product-title { font-family: 'Georgia', serif; font-size: 13pt; margin: 25px 0 20px 50px; color: #2e3532; }
    .product-sku { font-size: 8pt; color: #8c8275; margin-bottom: 10px; }
    .product-desc { font-size: 9.5pt; color: #5c5752; height: 45px; overflow: hidden; margin-bottom: 10px; }
    .product-price-row { display: table; width: 100%; border-top: 1px solid #e3ded5; padding-top: 8px; }
    .product-price { display: table-cell; font-family: 'Georgia', serif; font-size: 11.5pt; font-weight: bold; color: #4b6b94; vertical-align: middle; }
    .product-action { display: table-cell; text-align: right; white-space: nowrap; }
    
    .btn-add-cart { background-color: #8c8275; color: white; border: none; padding: 6px 12px; border-radius: 2px; font-size: 8pt; cursor: pointer; text-transform: uppercase; font-weight: bold; display: inline-block; margin-right: 30px; }
    .btn-add-cart.added { background-color: #4b6b94; }
    
    .btn-direct-chat { background-color: #25D366; color: white; text-decoration: none; padding: 6px 20px; border-radius: 15px; font-size: 8pt; font-weight: bold; text-transform: uppercase; display: inline-block; margin-right: 100px; }
    
    .cart-floating-bar { position: fixed; bottom: 20px; left: 50%; transform: translateX(-50%); background-color: #4b6b94; color: #f7f4ef; padding: 15px 30px; border-radius: 40px; width: 90%; max-width: 500px; box-shadow: 0 8px 24px rgba(0,0,0,0.2); z-index: 2000; display: none; }
    .cart-bar-inner { display: flex; justify-content: space-between; align-items: center; font-size: 10pt; }
    .btn-generate-proforma { background-color: #f7f4ef; color: #4b6b94; border: none; padding: 8px 16px; border-radius: 20px; font-weight: bold; cursor: pointer; }
    
    .proforma-invoice-container { background: white; padding: 40px; border-radius: 0; max-width: 850px; margin: 30px auto; border: 1px solid #d1c9bf; box-shadow: 0 4px 12px rgba(0,0,0,0.05); display: none; position: relative; }
    
    body.proforma-popup-mode .no-print-popup { display: none !important; }
    body.proforma-popup-mode .proforma-invoice-container { display: block !important; box-shadow: none; margin: 0 auto; border: none; }
    
    .invoice-header { display: table; width: 100%; border-bottom: 2px solid #4b6b94; padding-bottom: 15px; }
    .invoice-header-left { display: table-cell; width: 55%; vertical-align: top; }
    .invoice-header-right { display: table-cell; width: 45%; vertical-align: top; text-align: right; }
    
    .fadco-logo-txt { font-family: 'Georgia', serif; font-size: 32pt; font-weight: bold; color: #4b6b94; margin: 0; line-height: 1; }
    .fadco-logo-txt span { font-size: 16pt; color: #8c8275; font-weight: normal; font-family: sans-serif; }
    .fadco-legal-top { font-size: 8pt; color: #5c5752; line-height: 1.5; margin-top: 10px; }
    
    .document-title-badge { background-color: #4b6b94; color: white; display: inline-block; padding: 6px 16px; font-weight: bold; font-size: 12pt; letter-spacing: 1px; }
    
    .invoice-items-table { width: 100%; border-collapse: collapse; margin-top: 25px; }
    .invoice-items-table th { background-color: #4b6b94; color: white; padding: 8px 10px; font-size: 9pt; text-align: left; border: 1px solid #4b6b94; }
    .invoice-items-table td { padding: 10px; border: 1px solid #eae6de; font-size: 9.5pt; }
    
    .invoice-summary-layout { display: flex; justify-content: flex-end; margin-top: 20px; }
    .invoice-totals-table { width: 40%; border-collapse: collapse; }
    .invoice-totals-table td { padding: 8px; font-size: 9.5pt; border: 1px solid #eae6de; }
    .invoice-totals-table td:last-child { text-align: right; font-weight: bold; }
    .final-ttc-row { background-color: #eae6de; color: #2e3532; font-weight: bold; }
    
    .validity-notice { margin-top: 30px; font-size: 10pt; font-weight: bold; color: #4b6b94; border-left: 3px solid #8c8275; padding-left: 10px; }
    .fadco-official-footer { border-top: 1px solid #eae6de; margin-top: 40px; padding-top: 15px; font-size: 7.5pt; text-align: center; color: #5c5752; line-height: 1.6; }
    
    .btn-top-close { position: absolute; top: 20px; right: 20px; background: #8c8275; color: white; border: none; padding: 6px 14px; font-size: 8.5pt; font-weight: bold; cursor: pointer; border-radius: 4px; text-transform: uppercase; letter-spacing: 0.5px; }
    .btn-top-close:hover { background: #4b6b94; }

    .invoice-footer-actions { display: flex; justify-content: space-between; margin-top: 30px; gap: 10px; }
    .invoice-footer-actions button { padding: 12px 20px; border: none; border-radius: 4px; font-weight: bold; cursor: pointer; font-size: 9pt; text-transform: uppercase; }
    .btn-back { background-color: #eae6de; color: #2e3532; }
    .btn-print { background-color: #4b6b94; color: white; }
    .btn-whatsapp { background-color: #25D366; color: white; flex-grow: 1; }

    @media print {
        .no-print { display: none !important; }
        body { background: white; }
        .proforma-invoice-container { display: block !important; padding: 0; margin: 0; width: 100%; border: none; box-shadow: none; }
        .fadco-official-footer { position: absolute; bottom: 0; width: 100%; }
    }
</style>
"""

js_cart_script = r"""
<script>
let cart = {};

function addToProforma(sku, name, price, btnElement) {
    if (cart[sku]) { cart[sku].qty += 1; } else { cart[sku] = { name: name, price: price, qty: 1 }; }
    updateCartBar();
    if (btnElement) {
        btnElement.innerText = "✓ Ajouté (" + cart[sku].qty + ")";
        btnElement.classList.add('added');
    }
}

function updateCartBar() {
    let totalItems = 0;
    for (let sku in cart) { totalItems += cart[sku].qty; }
    let bar = document.getElementById('cartBar');
    let countEl = document.getElementById('cartCount');
    if (totalItems > 0) { bar.style.display = 'block'; countEl.innerText = totalItems; } else { bar.style.display = 'none'; }
}

function openProformaNewWindow() {
    let invoiceWin = window.open("", "_blank");
    let totalHT = 0;
    let itemsRowsHTML = "";
    
    for (let sku in cart) {
        let item = cart[sku];
        let totalItemPrice = item.price * item.qty;
        totalHT += totalItemPrice;
        itemsRowsHTML += `<tr>
            <td><strong>${sku.toUpperCase()}</strong></td>
            <td>${item.name}</td>
            <td style="text-align: right;">${item.price.toLocaleString('fr-FR')} FCFA</td>
            <td style="text-align: center;"><strong>${item.qty}</strong></td>
            <td style="text-align: right; font-weight:bold;">${totalItemPrice.toLocaleString('fr-FR')} FCFA</td>
        </tr>`;
    }
    
    let totalTVA = Math.round(totalHT * 0.18);
    let totalTTC = totalHT + totalTVA;
    let formattedDate = new Date().toLocaleDateString('fr-FR');
    let masterStyles = document.getElementsByTagName('style')[0].innerHTML;
    
    let popupDocumentHTML = `<!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Proforma Officielle - FADCO</title>
        <style>${masterStyles}</style>
    </head>
    <body class="proforma-popup-mode">
        <div class="proforma-invoice-container">
            <div class="invoice-header">
                <div class="invoice-header-left">
                    <div class="fadco-logo-txt">Fadco <span>company</span></div>
                    <div class="fadco-legal-top">
                        CC No 9104617E<br>
                        Régime réel d'imposition: Réel Normal<br>
                        Centre des Moyennes Entreprises Abidjan sud II<br>
                        RC No CI-ABJ-1991-B-158 551
                    </div>
                </div>
                <div class="invoice-header-right">
                    <div class="document-title-badge">DOCUMENT PROFORMA</div>
                    <p style="margin: 10px 0 0 0; font-size: 10pt;"><strong>Date:</strong> ${formattedDate}</p>
                    <p style="margin: 3px 0 0 0; font-size: 10pt;"><strong>Client:</strong> Client Provisoire</p>
                </div>
            </div>

            <table class="invoice-items-table">
                <thead>
                    <tr>
                        <th style="width: 15%;">CODE</th>
                        <th style="width: 50%;">DESIGNATION</th>
                        <th style="text-align: right; width: 15%;">PU NET HT</th>
                        <th style="text-align: center; width: 8%;">QUANT</th>
                        <th style="text-align: right; width: 12%;">TOTAL HT</th>
                    </tr>
                </thead>
                <tbody>${itemsRowsHTML}</tbody>
            </table>

            <div class="invoice-summary-layout">
                <table class="invoice-totals-table">
                    <tr>
                        <td>TOTAL HT</td>
                        <td>${totalHT.toLocaleString('fr-FR')} FCFA</td>
                    </tr>
                    <tr>
                        <td>TOTAL TVA (18%)</td>
                        <td>${totalTVA.toLocaleString('fr-FR')} FCFA</td>
                    </tr>
                    <tr class="final-ttc-row">
                        <td>TOTAL TTC</td>
                        <td>${totalTTC.toLocaleString('fr-FR')} FCFA</td>
                    </tr>
                </table>
            </div>
            
            <div class="validity-notice">
                Cette offre est valable pour 15 jours<br>
                <span style="font-size:8pt; color:#8c8275;">Timbre payé sur état - Autorisation no 138 du 19/03/99</span>
            </div>

            <div class="fadco-official-footer">
                S.A. au capital de 1 000 000 000 FCFA - Abidjan, Treichville VGE - face SOLIBRA - 01 B.P 7205 ABIDJAN COTE D'IVOIRE<br>
                Tél.: (225) 27.21.75.73.55 / 27.21.24.62.33 - Fax: (225) 27.21.75.73.58 - SGCI: C1008 01111 011155279196 56<br>
                Site web: fadcocompany.com - Facebook/Fadcocompany - E-mail: commercial@fadcocompany.com / carrelage@fadcocompany.com
            </div>

            <div class="invoice-footer-actions no-print">
                <button class="btn-back" onclick="window.close()">✕ Fermer la page</button>
                <button class="btn-print" onclick="window.print()">🖨️ Imprimer / Enregistrer PDF</button>
                <button class="btn-whatsapp" onclick="parentWhatsAppSubmit()">💬 Envoyer via WhatsApp</button>
            </div>
        </div>
        
        <script>
        function parentWhatsAppSubmit() {
            let text = "*DEMANDE DE PROFORMA - FADCO COMPANY*\\n\\n";
            text += "${encodeURIComponent(buildTextPayload())}";
            window.open("https://wa.me/2250170858208?text=" + text, '_blank');
        }
        <\/script>
    </body>
    </html>`;
    
    function buildTextPayload() {
        let txt = "";
        for (let sku in cart) {
            let item = cart[sku];
            txt += `- ${sku.toUpperCase()} : ${item.name} (Qté: ${item.qty}) -> ${(item.price * item.qty).toLocaleString('fr-FR')} FCFA\\n`;
        }
        txt += `\\n*TOTAL HT : ${totalHT.toLocaleString('fr-FR')} FCFA*\\n*TVA (18%) : ${totalTVA.toLocaleString('fr-FR')} FCFA*\\n*TOTAL TTC : ${totalTTC.toLocaleString('fr-FR')} FCFA*`;
        return txt;
    }
    
    invoiceWin.document.open();
    invoiceWin.document.write(popupDocumentHTML);
    invoiceWin.document.close();
}

function showProformaView() { openProformaNewWindow(); }
function hideProformaView() { document.getElementById('proformaInvoiceView').style.display = 'none'; }
function sendProformaToWhatsApp() {}
</script>
"""

final_html = f"""<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <title>Fadco Company - Catalogue &amp; Devis</title>
    {css_styles}
</head>
<body>
    <div class="no-print no-print-popup">
        {html_pages[0]}
        {''.join(html_pages[1:])}
    </div>
    {cart_and_invoice_html}
    {js_cart_script}
</body>
</html>
"""

with open('catalogue.html', 'w', encoding='utf-8') as f:
    f.write(final_html)
print("🎉 Catalogue Fadco Company mis à jour (sans barre de recherche) !")