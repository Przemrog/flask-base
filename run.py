from app import create_app

app = create_app()

if __name__ == "__main__":
    # [OWASP A02/A10] serwer deweloperski z debug=True -> pelny traceback w odpowiedzi (wariant bazowy)
    app.run(host="0.0.0.0", port=8080, debug=True)
