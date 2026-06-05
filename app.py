from flask import Flask, render_template, request, redirect, url_for, flash
from datetime import datetime
import blockchain

app = Flask(__name__)
app.secret_key = "dev-secret-key-change-later"


def log_action(action: str, details: dict | None = None) -> None:
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"[{timestamp}] {action}")
    if details:
        for key, value in details.items():
            print(f"  - {key}: {value}")


@app.route("/")
def index():
    accounts = []
    connection_ok = False
    error = None
    try:
        accounts = blockchain.get_accounts()
        connection_ok = True
        log_action("Conturi incarcate", {"numar_conturi": len(accounts)})
    except Exception as exc:
        error = str(exc)
        log_action("Eroare conexiune", {"eroare": error})
    return render_template("index.html", accounts=accounts, connection_ok=connection_ok, error=error)


@app.post("/send")
def send():
    try:
        sender = int(request.form["sender"])
        receiver = int(request.form["receiver"])
        amount = float(request.form["amount"])
        result = blockchain.send_eth(sender, receiver, amount)
        log_action("Transfer ETH", result)
        flash(f"Transfer reusit. TX: {result['tx_hash']}", "success")
    except Exception as exc:
        log_action("Eroare transfer", {"eroare": str(exc)})
        flash(str(exc), "error")
    return redirect(url_for("index"))


@app.post("/message")
def message():
    try:
        sender = int(request.form["sender"])
        receiver = int(request.form["receiver"])
        text = request.form["message"]
        result = blockchain.store_message(sender, receiver, text)
        log_action("Mesaj stocat in blockchain", result)
        flash(f"Mesaj stocat. TX: {result['tx_hash']}", "success")
    except Exception as exc:
        log_action("Eroare stocare mesaj", {"eroare": str(exc)})
        flash(str(exc), "error")
    return redirect(url_for("index"))


@app.post("/read")
def read():
    accounts = []
    result = None
    error = None
    try:
        tx_hash = request.form["tx_hash"].strip()
        result = blockchain.read_message(tx_hash)
        accounts = blockchain.get_accounts()
        log_action("Mesaj citit din blockchain", result)
    except Exception as exc:
        error = str(exc)
        log_action("Eroare citire mesaj", {"eroare": error})
    return render_template("index.html", accounts=accounts, connection_ok=True, read_result=result, error=error)


@app.post("/history")
def history():
    accounts = []
    history_result = []
    selected_account = None
    error = None
    try:
        selected_account = int(request.form["account"])
        history_result = blockchain.get_history(selected_account)
        accounts = blockchain.get_accounts()
        log_action("Istoric cont", {"cont": selected_account, "tranzactii": len(history_result)})
    except Exception as exc:
        error = str(exc)
        log_action("Eroare istoric", {"eroare": error})
    return render_template(
        "index.html",
        accounts=accounts,
        connection_ok=True,
        history_result=history_result,
        selected_account=selected_account,
        error=error,
    )


if __name__ == "__main__":
    print("Pornesc LocalChain Wallet Web UI...")
    print("Deschide in browser: http://127.0.0.1:5000")
    app.run(debug=True)
