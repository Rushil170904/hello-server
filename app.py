from flask import Flask, request

app = Flask(__name__)

@app.route('/hello', methods=['POST'])
def hello():

    # receive message from client
    message = request.data.decode()

    print("Received:", message)

    # send reply back
    return f"Server received: {message}"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)