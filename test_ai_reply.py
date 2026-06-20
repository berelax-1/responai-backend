import time # 1. Tambahkan ini di baris paling atas
from serpapi import GoogleSearch
from google import genai

API_KEY_SERPAPI = "kunci_serpapi_nanti_diisi_di_render"
API_KEY_GEMINI = "kunci_gemini_nanti_diisi_di_render"

client = genai.Client(api_key=API_KEY_GEMINI)

print("🥷 1. Ninja SerpApi sedang melacak lokasi...")

search_params = {
  "engine": "google_maps",
  "q": "Kopi Kenangan Tembalang",
  "type": "search",
  "api_key": API_KEY_SERPAPI
}

try:
    search = GoogleSearch(search_params)
    results = search.get_dict()

    if "local_results" in results and len(results["local_results"]) > 0:
        target_tempat = results["local_results"][0]
        nama_tempat = target_tempat.get("title")
        data_id = target_tempat.get("data_id")
        
        print(f"✅ Data ID ditemukan! Menyedot ulasan...\n")
        
        review_params = {
          "engine": "google_maps_reviews",
          "data_id": data_id,
          "hl": "id",
          "api_key": API_KEY_SERPAPI
        }
        
        review_search = GoogleSearch(review_params)
        review_results = review_search.get_dict()
        ulasan_list = review_results.get("reviews", [])
        
        print(f"=== HASIL ULASAN & DRAF BALASAN AI UNTUK {nama_tempat} ===\n")
        
        if not ulasan_list:
            print("Belum ada ulasan teks untuk tempat ini.")
        else:
            for review in ulasan_list[:3]:
                nama_user = review.get("user", {}).get("name", "Tanpa Nama")
                rating_user = review.get("rating", "?")
                teks = review.get("snippet", "(Hanya memberikan rating bintang, tanpa teks)")
                
                print(f"👤 Pelanggan : {nama_user}")
                print(f"⭐ Rating    : {rating_user}/5")
                print(f"💬 Ulasan    : {teks}")
                
                print("🧠 AI sedang meracik balasan...")
                prompt_ai = f"""
                Kamu adalah asisten customer service yang ramah dan profesional untuk {nama_tempat}.
                Tolong buatkan balasan untuk ulasan pelanggan berikut ini:
                Nama Pelanggan: {nama_user}
                Rating: {rating_user} dari 5 bintang
                Teks Ulasan: "{teks}"
                
                Syarat balasan:
                1. Gunakan bahasa Indonesia yang santai tapi sopan (bisa pakai sapaan Kak).
                2. Ucapkan terima kasih jika ratingnya bagus, atau minta maaf dan berikan solusi jika ratingnya buruk.
                3. Maksimal 2 kalimat saja agar tidak terlalu panjang.
                """
                
                # Kita pasang Try-Except di SINI agar kalau AI batuk, program tidak mati!
                try:
                    response = client.models.generate_content(
                        model='gemini-2.5-flash-lite', # Ini dia mesin baru kita!
                        contents=prompt_ai
                    )
                    print(f"✅ Draf Balasan:\n{response.text.strip()}")
                except Exception as ai_error:
                    print(f"⚠️ Gagal meracik balasan untuk {nama_user} karena antrean server Google penuh.")
                    print(f"Detail error: {ai_error}")
                
                print("-" * 60 + "\n")
                
                print("⏳ Istirahat 10 detik biar server Google bisa bernapas...")
                time.sleep(10) 
                
    else:
        print("❌ Tempat tidak ditemukan di Google Maps.")

except Exception as e:
    print(f"❌ Yah, ada error sistem bro: {e}")