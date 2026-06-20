from serpapi import GoogleSearch

# 1. Paste API Key SerpApi kamu di sini
API_KEY_SERPAPI = "kunci_serpapi_nanti_diisi_di_render"

print("🥷 Ninja SerpApi sedang melacak lokasi Kopi Kenangan Tembalang...")

# LANGKAH 1: Cari lokasi bisnisnya dulu untuk mendapatkan ID unik (data_id)
search_params = {
  "engine": "google_maps",
  "q": "Kopi Kenangan Tembalang",
  "type": "search",
  "api_key": API_KEY_SERPAPI
}

try:
    search = GoogleSearch(search_params)
    results = search.get_dict()

    # Cek apakah lokasinya ketemu di daftar pencarian (local_results)
    if "local_results" in results and len(results["local_results"]) > 0:
        target_tempat = results["local_results"][0] # Ambil hasil pencarian teratas
        nama_tempat = target_tempat.get("title")
        data_id = target_tempat.get("data_id")
        
        print(f"✅ KTP Lokasi ditemukan: {nama_tempat} (ID: {data_id[:10]}...)")
        print(f"Menyusup masuk untuk menyedot ulasan pelanggan, tunggu sebentar...\n")
        
        # LANGKAH 2: Gunakan data_id untuk menyedot teks ulasan pelanggan
        review_params = {
          "engine": "google_maps_reviews",
          "data_id": data_id,
          "hl": "id",
          "api_key": API_KEY_SERPAPI
        }
        
        review_search = GoogleSearch(review_params)
        review_results = review_search.get_dict()
        
        ulasan_list = review_results.get("reviews", [])
        
        print(f"=== HASIL ULASAN: {nama_tempat} ===")
        
        if not ulasan_list:
            print("Belum ada ulasan teks untuk tempat ini.")
        else:
            # Tampilkan 3 ulasan teratas
            for review in ulasan_list[:3]:
                nama_user = review.get("user", {}).get("name", "Tanpa Nama")
                rating_user = review.get("rating", "?")
                teks = review.get("snippet", "(Hanya memberikan rating bintang, tanpa teks)")
                waktu = review.get("date", "Waktu tidak diketahui")
                
                print(f"👤 {nama_user} ({waktu})")
                print(f"⭐ Rating : {rating_user}/5")
                print(f"💬 Ulasan : {teks}")
                print("-" * 50)
    else:
        print("❌ Tempat tidak ditemukan di Google Maps. Coba ubah kata kunci pencarian.")

except Exception as e:
    print(f"❌ Yah, ada error bro: {e}")