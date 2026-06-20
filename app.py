import streamlit as st
import time
from serpapi import GoogleSearch
from google import genai

# --- 1. MASUKKAN API KEY KAMU DI SINI ---
API_KEY_SERPAPI = "kunci_serpapi_nanti_diisi_di_render"
API_KEY_GEMINI = "kunci_gemini_nanti_diisi_di_render"

# --- 2. PENGATURAN TAMPILAN WEB ---
st.set_page_config(page_title="ResponAI", page_icon="🤖", layout="centered")
st.title("🤖 ResponAI")
st.subheader("Otomatisasi Balasan Review Google Maps")
st.write("Masukkan nama bisnis untuk menyedot ulasan terbaru dan meracik draf balasan AI.")

# --- 3. INPUT DARI PENGGUNA ---
nama_target = st.text_input("Nama Bisnis & Kota (contoh: Kopi Kenangan Tembalang):")

# Tombol Eksekusi
if st.button("Sedot & Balas Sekarang!"):
    if nama_target:
        # Menampilkan animasi loading
        with st.spinner('Menyusup ke Google Maps dan mengaktifkan AI... Mohon tunggu...'):
            client = genai.Client(api_key=API_KEY_GEMINI)
            
            search_params = {
              "engine": "google_maps",
              "q": nama_target,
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
                    
                    st.success(f"✅ Lokasi ditemukan: **{nama_tempat}**")
                    
                    review_params = {
                      "engine": "google_maps_reviews",
                      "data_id": data_id,
                      "hl": "id",
                      "api_key": API_KEY_SERPAPI
                    }
                    
                    review_search = GoogleSearch(review_params)
                    review_results = review_search.get_dict()
                    ulasan_list = review_results.get("reviews", [])
                    
                    if not ulasan_list:
                        st.warning("Belum ada ulasan teks untuk tempat ini.")
                    else:
                        st.markdown("### Hasil Ulasan & Draf AI")
                        # Loop untuk 3 ulasan teratas
                        for review in ulasan_list[:3]:
                            nama_user = review.get("user", {}).get("name", "Tanpa Nama")
                            rating_user = review.get("rating", "?")
                            teks = review.get("snippet", "(Hanya memberikan rating bintang)")
                            
                            # Membungkus info ulasan di web
                            st.markdown("---")
                            st.markdown(f"**👤 {nama_user}** | ⭐ {rating_user}/5")
                            st.info(f"💬: {teks}")
                            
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
                            
                            try:
                                # Pakai model andalan kita
                                response = client.models.generate_content(
                                    model='gemini-2.5-flash-lite',
                                    contents=prompt_ai
                                )
                                # Menampilkan balasan AI di kotak hijau
                                st.success(f"**🤖 Draf Balasan AI:**\n\n{response.text.strip()}")
                            except Exception as ai_error:
                                st.error(f"⚠️ Gagal meracik balasan AI. Error: {ai_error}")
                            
                            # Jeda sedikit agar tampilan tidak freeze
                            time.sleep(2) 
                            
                else:
                    st.error("❌ Tempat tidak ditemukan di Google Maps. Coba kata kunci yang lebih spesifik.")
            
            except Exception as e:
                st.error(f"❌ Terjadi kesalahan sistem: {e}")
    else:
        st.warning("⚠️ Kolom nama bisnis tidak boleh kosong ya!")