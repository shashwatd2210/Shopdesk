# ShopDesk — Python + MySQL edition

This edition uses **Python, Flask, and MySQL only for application logic**. The browser pages are server-rendered HTML with CSS styling; there is no JavaScript file and no SQLite database.

## Requirements

- Python 3.10 or newer
- MySQL Server running on this computer (default port 3306)
- A MySQL account allowed to create the `shopdesk` database and tables (the default settings use `root`)

## Run on Windows

1. Install and start MySQL Server.
2. Open `settings.py` and set `MYSQL_USER` and `MYSQL_PASSWORD` to your MySQL account. Keep `MYSQL_DATABASE` as `shopdesk` unless you want a different database name.
3. Open this folder in VS Code and double-click `start.bat`, or use the VS Code terminal:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   python app.py
   ```

4. Open `http://127.0.0.1:5000` in your browser. Keep the terminal open while using ShopDesk; press **Ctrl+C** there to stop it.

## Open it on your phone

Connect the phone and computer to the same Wi-Fi network. Start ShopDesk on the computer, find its local IPv4 address with `ipconfig` (look under the active Wi-Fi adapter), then enter `http://COMPUTER-IP:5000` on the phone, replacing `COMPUTER-IP` with that address (for example, `http://192.168.1.20:5000`). If Windows Firewall asks, allow Python on your private network. The app must keep running on the computer. The Flask development server is for trusted local networks, not public internet hosting.

On first launch, Python connects to MySQL, creates the `shopdesk` database and tables, and adds a sample shop with sample products. If MySQL is installed with a different host, port, username, or password, edit those values in `settings.py`.

## Included

- Separate shop workspaces, with add, enable, disable, and confirmed permanent delete actions
- Product catalogue and stock tracking
- Shop-specific customer records linked to bills
- Bills with up to five product lines, calculated totals, and automatic stock reduction
- Sales overview and full bill history
- One-click PDF download for each bill
- Shop, product, and bill data stored in MySQL
- No browser JavaScript
- English, Hindi, Marathi, and Gujarati interface selection

Deleting a shop permanently cascades to its products, bills, and bill items in MySQL. Disabling a shop keeps all records and prevents new products or bills until it is enabled again.

The app updates an existing `bills` table on startup by adding a nullable `customer_id` column and its foreign key. Existing bills keep their saved customer name; new bills can be linked to a customer record from the selected shop.

## Files

- `app.py` — Flask routes, MySQL connection, and schema initialization
- `settings.py` — local MySQL connection settings
- `templates/` — server-rendered HTML pages and forms
- `static/style.css` — visual styling
- `requirements.txt` — Flask and MySQL Connector/Python dependencies
- `start.bat` — Windows setup and launcher

MySQL Connector/Python uses bound `%s` parameters in SQL statements so form values are passed as data rather than inserted into SQL text.

To delete a shop, select it in the left sidebar and choose **Delete this shop**, or open **Manage shops** and choose **Delete** beside the shop. The confirmation page explains which shop records will be removed before you submit.
