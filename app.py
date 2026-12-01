import streamlit as st

from models.anggota import Anggota
from models.buku import Buku
from models.petugas import Petugas


def init_data():
    """Buat satu Petugas (penampung seluruh data) beserta data contoh."""
    petugas = Petugas("P001", "Rina Petugas", 82233445566, "admin", "admin123")
    petugas.tambah_buku(Buku("B001", "Pemrograman Python", "Andi", 3))
    petugas.tambah_buku(Buku("B002", "Basis Data", "Siti", 2))
    petugas.tambah_buku(Buku("B003", "Struktur Data", "Budi", 1))
    petugas.tambah_anggota(Anggota("A001", "Akhmad", 81234567890))
    petugas.tambah_anggota(Anggota("A002", "Irsyad", 81234567891))
    petugas.tambah_anggota(Anggota("A003", "Rizal", 81234567892))
    return petugas


if "petugas" not in st.session_state:
    st.session_state.petugas = init_data()
    st.session_state.login = False
    st.session_state.no_transaksi = 0

petugas = st.session_state.petugas

st.title("Sistem Peminjaman Buku Perpustakaan")
peran = st.sidebar.radio("Masuk sebagai", ["Anggota", "Petugas"])


def tabel_buku(daftar):
    st.table([
        {"ID": b.get_id(), "Judul": b.get_judul(),
         "Penulis": b.get_penulis(), "Stok": b.get_stok()}
        for b in daftar
    ])


if peran == "Petugas":
    if not st.session_state.login:
        st.subheader("Login Petugas")
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        st.caption("Contoh akun: admin / admin123")
        if st.button("Login"):
            if petugas.login(username, password):
                st.session_state.login = True
                st.rerun()
            else:
                st.error("Username atau password salah.")
    else:
        if st.sidebar.button("Logout"):
            st.session_state.login = False
            st.rerun()

        menu = st.tabs(["Buku", "Anggota", "Transaksi"])

        with menu[0]:
            st.subheader("Data Buku")
            tabel_buku(petugas.get_daftar_buku())

            st.markdown("**Tambah buku**")
            id_b = st.text_input("ID Buku", key="tb_id")
            judul = st.text_input("Judul", key="tb_judul")
            penulis = st.text_input("Penulis", key="tb_penulis")
            stok = st.number_input("Stok", min_value=0, step=1, key="tb_stok")
            if st.button("Tambah Buku"):
                if not (id_b.strip() and judul.strip() and penulis.strip()):
                    st.warning("ID, judul, dan penulis tidak boleh kosong.")
                elif petugas.tambah_buku(Buku(id_b.strip(), judul.strip(), penulis.strip(), int(stok))):
                    st.success("Buku berhasil ditambahkan.")
                    st.rerun()
                else:
                    st.error("ID buku sudah terdaftar.")

            st.markdown("**Ubah / hapus buku**")
            daftar = petugas.get_daftar_buku()
            if daftar:
                pilih = st.selectbox("Pilih buku", [b.get_id() for b in daftar], key="ub_pilih")
                buku = petugas.cari_buku(pilih)
                judul_u = st.text_input("Judul", buku.get_judul(), key=f"ub_judul_{pilih}")
                penulis_u = st.text_input("Penulis", buku.get_penulis(), key=f"ub_penulis_{pilih}")
                stok_u = st.number_input("Stok", min_value=0, step=1, value=buku.get_stok(),
                                         key=f"ub_stok_{pilih}")
                kiri, kanan = st.columns(2)
                if kiri.button("Simpan Perubahan"):
                    if petugas.ubah_buku(pilih, judul_u.strip(), penulis_u.strip(), int(stok_u)):
                        st.success("Data buku diubah.")
                        st.rerun()
                    else:
                        st.error("Gagal mengubah buku.")
                if kanan.button("Hapus Buku"):
                    if petugas.hapus_buku(pilih):
                        st.success("Buku dihapus.")
                        st.rerun()
                    else:
                        st.error("Buku tidak bisa dihapus (masih dipinjam).")

        with menu[1]:
            st.subheader("Data Anggota")
            st.table([
                {"ID": a.get_id(), "Nama": a.get_nama(), "No Telepon": a.get_no_telepon(),
                 "Sedang Dipinjam": a.get_jumlah_pinjam()}
                for a in petugas.get_daftar_anggota()
            ])
            st.markdown("**Tambah anggota**")
            id_a = st.text_input("ID Anggota", key="ta_id")
            nama = st.text_input("Nama", key="ta_nama")
            telp = st.number_input("No Telepon", min_value=0, step=1, key="ta_telp")
            if st.button("Tambah Anggota"):
                if not (id_a.strip() and nama.strip()):
                    st.warning("ID dan nama tidak boleh kosong.")
                elif petugas.tambah_anggota(Anggota(id_a.strip(), nama.strip(), int(telp))):
                    st.success("Anggota berhasil ditambahkan.")
                    st.rerun()
                else:
                    st.error("ID anggota sudah terdaftar.")

            st.markdown("**Hapus anggota**")
            daftar_a = petugas.get_daftar_anggota()
            if daftar_a:
                hapus_id = st.selectbox("Pilih anggota", [a.get_id() for a in daftar_a], key="ha_pilih")
                if st.button("Hapus Anggota"):
                    if petugas.hapus_anggota(hapus_id):
                        st.success("Anggota dihapus.")
                        st.rerun()
                    else:
                        st.error("Anggota tidak bisa dihapus (masih punya pinjaman aktif).")

        with menu[2]:
            st.subheader("Riwayat Transaksi")
            st.table([
                {"ID": p.get_id(), "Anggota": p.get_anggota().get_nama(),
                 "Buku": p.get_buku().get_judul(), "Tgl Pinjam": str(p.get_tanggal_pinjam()),
                 "Tgl Kembali": str(p.get_tanggal_kembali() or "-"), "Status": p.get_status()}
                for p in petugas.get_daftar_peminjaman()
            ])

else:
    daftar_a = petugas.get_daftar_anggota()
    if not daftar_a:
        st.info("Belum ada anggota terdaftar. Minta petugas menambahkannya.")
    else:
        id_anggota = st.sidebar.selectbox(
            "Anggota", [a.get_id() for a in daftar_a],
            format_func=lambda i: f"{i} - {petugas.cari_anggota(i).get_nama()}")
        anggota = petugas.cari_anggota(id_anggota)
        st.write(f"Halo, **{anggota.get_nama()}** — sedang meminjam "
                 f"{anggota.get_jumlah_pinjam()}/{Anggota.BATAS_PINJAM} buku")

        tab = st.tabs(["Cari Buku", "Pinjam", "Kembalikan"])

        with tab[0]:
            kata = st.text_input("Kata kunci (judul / penulis)")
            tabel_buku(anggota.cari_buku(petugas.get_daftar_buku(), kata))

        with tab[1]:
            tersedia = [b for b in petugas.get_daftar_buku() if b.tersedia()]
            if not tersedia:
                st.info("Tidak ada buku yang tersedia.")
            else:
                id_buku = st.selectbox(
                    "Pilih buku", [b.get_id() for b in tersedia],
                    format_func=lambda i: petugas.cari_buku(i).get_judul())
                if st.button("Pinjam Buku"):
                    st.session_state.no_transaksi += 1
                    id_p = f"T{st.session_state.no_transaksi:03d}"
                    try:
                        p = anggota.pinjam_buku(petugas.cari_buku(id_buku), id_p)
                        petugas.catat_transaksi(p)
                        st.success(f"Berhasil meminjam. ID transaksi: {id_p}. "
                                   f"Batas {p.LAMA_PINJAM} hari.")
                    except ValueError as e:
                        st.session_state.no_transaksi -= 1
                        st.error(str(e))

        with tab[2]:
            aktif = [p for p in petugas.get_daftar_peminjaman()
                     if p.get_anggota() is anggota and p.get_status() == "Dipinjam"]
            if not aktif:
                st.info("Tidak ada buku yang sedang dipinjam.")
            else:
                id_p = st.selectbox(
                    "Pilih peminjaman", [p.get_id() for p in aktif],
                    format_func=lambda i: f"{i} - {petugas.cari_peminjaman(i).get_buku().get_judul()}")
                if st.button("Kembalikan Buku"):
                    denda = anggota.kembalikan_buku(petugas.cari_peminjaman(id_p))
                    st.success("Buku dikembalikan.")
                    if denda:
                        st.warning(f"Denda keterlambatan: Rp{denda:,}")