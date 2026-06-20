from flask import Flask, request, jsonify
from flask_cors import CORS
from serpapi import GoogleSearch
from google import genai
import time

app = Flask(__name__)
CORS(app)

API_KEY_SERPAPI = "kunci_serpapi_nanti_diisi_di_render"
API_KEY_GEMINI = "kunci_gemini_nanti_diisi_di_render"

client = genai.Client(api_key=API_KEY_GEMINI)


@app.route('/api/sedot_ulasan', methods=['POST'])
def sedot_ulasan():
    data = request.get_json(silent=True) or {}
    nama_target = data.get("nama_bisnis", "").strip()

    if not nama_target:
        return jsonify({
            "status": "error",
            "pesan": "Nama bisnis kosong."
        }), 400

    # Bantu SerpAPI dengan konteks lokasi Indonesia/Semarang
    query_maps = f"{nama_target} Semarang Jawa Tengah"

    search_params = {
        "engine": "google_maps",
        "q": query_maps,
        "type": "search",
        "hl": "id",
        "gl": "id",
        "api_key": API_KEY_SERPAPI
    }

    try:
        search = GoogleSearch(search_params)
        results = search.get_dict()

        # Debug sementara. Lihat di terminal Flask.
        print("QUERY MAPS:", query_maps)
        print("SERPAPI RESPONSE:", results)

        if "error" in results:
            return jsonify({
                "status": "error",
                "pesan": f"SerpAPI error: {results.get('error')}"
            }), 500

        local_results = results.get("local_results", [])

        if not local_results:
            return jsonify({
                "status": "error",
                "pesan": f"Tempat tidak ditemukan di Google Maps untuk query: {query_maps}"
            }), 404

        target_tempat = local_results[0]
        nama_tempat = target_tempat.get("title", nama_target)
        data_id = target_tempat.get("data_id")

        if not data_id:
            return jsonify({
                "status": "error",
                "pesan": "Tempat ditemukan, tapi data_id Google Maps tidak tersedia."
            }), 404

        review_params = {
            "engine": "google_maps_reviews",
            "data_id": data_id,
            "hl": "id",
            "gl": "id",
            "api_key": API_KEY_SERPAPI
        }

        review_search = GoogleSearch(review_params)
        review_results = review_search.get_dict()

        print("REVIEW RESPONSE:", review_results)

        if "error" in review_results:
            return jsonify({
                "status": "error",
                "pesan": f"SerpAPI review error: {review_results.get('error')}"
            }), 500

        ulasan_list = review_results.get("reviews", [])

        if not ulasan_list:
            return jsonify({
                "status": "sukses",
                "nama_tempat": nama_tempat,
                "data": [],
                "pesan": "Tempat ditemukan, tapi review belum tersedia dari SerpAPI."
            })

        hasil_akhir = []

        for review in ulasan_list[:3]:
            nama_user = review.get("user", {}).get("name", "Tanpa Nama")
            rating_user = review.get("rating", "?")

            teks = (
                review.get("snippet")
                or review.get("extracted_snippet", {}).get("original")
                or "(Hanya memberikan rating bintang)"
            )

            prompt_ai = f"""
Kamu adalah asisten customer service yang ramah dan profesional untuk {nama_tempat}.

Tolong buatkan balasan untuk ulasan pelanggan berikut ini:

Nama Pelanggan: {nama_user}
Rating: {rating_user} dari 5 bintang
Teks Ulasan: "{teks}"

Syarat balasan:
1. Gunakan bahasa Indonesia yang santai tapi sopan, boleh pakai sapaan Kak.
2. Ucapkan terima kasih jika ratingnya bagus.
3. Minta maaf dan beri respon empatik jika ratingnya buruk.
4. Maksimal 2 kalimat saja.
"""

            try:
                response = client.models.generate_content(
                    model="gemini-2.5-flash-lite",
                    contents=prompt_ai
                )
                draf_balasan = response.text.strip()
            except Exception as e:
                draf_balasan = f"Error AI: {str(e)}"

            hasil_akhir.append({
                "nama_pelanggan": nama_user,
                "rating": rating_user,
                "teks_ulasan": teks,
                "draf_ai": draf_balasan
            })

            time.sleep(1)

        return jsonify({
            "status": "sukses",
            "nama_tempat": nama_tempat,
            "data": hasil_akhir
        })

    except Exception as e:
        return jsonify({
            "status": "error",
            "pesan": str(e)
        }), 500


if __name__ == "__main__":
    print("Server Backend ResponAI menyala di http://localhost:5000")
    app.run(debug=True, port=5000)