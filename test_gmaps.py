import os.path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# Scope untuk mengelola data bisnis (wajib persis seperti ini)
SCOPES = ['https://www.googleapis.com/auth/business.manage']

def get_service():
    creds = None
    # File token.json menyimpan akses agar kamu tidak perlu login ulang tiap saat script dijalankan
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    
    # Kalau belum ada token atau token expired, minta login
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
            # Membuka tab browser otomatis untuk minta izin
            creds = flow.run_local_server(port=0)
        
        # Simpan token baru
        with open('token.json', 'w') as token:
            token.write(creds.to_json())

    # Membangun koneksi (service) ke My Business API
    return build('mybusinessaccountmanagement', 'v1', credentials=creds)

try:
    print("Mencoba mengetuk pintu server Google...")
    service = get_service()
    
    # Mencoba mengambil daftar akun bisnis yang terkait dengan emailmu
    accounts = service.accounts().list().execute()
    
    print("\n✅ KONEKSI BERHASIL TEMBUS!")
    print("Daftar Akun Bisnis yang terdeteksi:")
    print(accounts)

except Exception as e:
    print(f"\n❌ Gagal melakukan koneksi: {e}")