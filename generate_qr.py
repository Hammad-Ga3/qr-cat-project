import qrcode

# Local test QR: works on the same computer only.
# For other people to scan over the internet, deploy the app to an HTTPS host
# and replace this URL with your deployed website address.
URL = "http://127.0.0.1:5000/"

img = qrcode.make(URL)
img.save("scan_qr.png")
print("QR saved as scan_qr.png")
