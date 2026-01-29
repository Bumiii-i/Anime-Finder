import streamlit as st
import requests

SERVER_URL = "http://127.0.0.1:5000"

st.set_page_config(page_title="Anime Finder", page_icon="🎌")

# --- FUNGSI ---
def save_anime(anime_data):
    res = requests.post(f"{SERVER_URL}/save", json=anime_data)
    data = res.json()
    if data.get("status") == "success":
        st.toast(f"✅ {data['message']}")
    else:
        st.toast(f"⚠️ {data['message']}")

def delete_anime(anime_url):
    res = requests.post(f"{SERVER_URL}/delete", json={"url": anime_url})
    if res.status_code == 200:
        st.toast("🗑️ Anime dihapus dari favorit")
    else:
        st.toast("Gagal menghapus")

# --- SESSION STATE ---
if 'search_results' not in st.session_state:
    st.session_state['search_results'] = []

# --- UI ---
st.title("⛩️ Aplikasi Pencari Anime")
menu = st.sidebar.selectbox("Menu Utama", ["Pencarian", "Favorit"])

# --- HALAMAN PENCARIAN ---
if menu == "Pencarian":
    st.header("Cari Anime")
    
    col_input, col_btn = st.columns([3, 1])
    with col_input:
        query = st.text_input("Judul Anime:", placeholder="Masukkan Judul Anime")
    with col_btn:
        st.write("")
        st.write("")
        cari_btn = st.button("Cari 🔍", use_container_width=True)

    if cari_btn and query:
        with st.spinner("Mencari..."):
            res = requests.get(f"{SERVER_URL}/search", params={"q": query})
            
            if res.status_code == 200:
                st.session_state['search_results'] = res.json()
            else:
                st.error("Ada masalah dengan data server.")

    if st.session_state['search_results']:
        col_res, col_clear = st.columns([4, 1])
        with col_res:
            st.success(f"Ditemukan {len(st.session_state['search_results'])} anime:")
        with col_clear:
            if st.button("Hapus Hasil 🗑️"):
                st.session_state['search_results'] = []
                st.rerun()

        for anime in st.session_state['search_results']:
            with st.container(border=True):
                c1, c2 = st.columns([4, 1])
                with c1:
                    st.subheader(anime['title'])
                    st.caption(f"Score: {anime['score']} | [Link MAL]({anime['url']})")
                    desc = anime['synopsis'] if anime['synopsis'] else "Tidak ada deskripsi."
                    st.write(desc[:200] + "..." if len(desc) > 200 else desc)
                with c2:
                    st.write("")
                    st.button("Simpan ❤️", key=f"save_{anime['url']}", on_click=save_anime, args=(anime,))

# --- HALAMAN FAVORIT ---
elif menu == "Favorit":
    st.header("Daftar Favorit")
    
    if st.button("Refresh List 🔄"):
        st.rerun()

    res = requests.get(f"{SERVER_URL}/favorites")
    
    if res.status_code == 200:
        favorites = res.json()
        
        if not favorites:
            st.info("Belum ada anime favorit.")
        else:
            for anime in favorites:
                with st.container(border=True):
                    col_text, col_action = st.columns([4, 1])
                    with col_text:
                        st.subheader(anime['title'])
                        st.write(f"⭐ Score: {anime['score']}")
                        st.markdown(f"🔗 [Buka di MyAnimeList]({anime['url']})")
                    with col_action:
                        st.write("")
                        st.button(
                            "Hapus ❌", 
                            key=f"del_{anime['url']}", 
                            on_click=delete_anime, 
                            args=(anime['url'],)
                        )
    else:
        st.error("Gagal mengambil data dari server.")