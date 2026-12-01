from datetime import timedelta

class Peminjaman:
    LAMA_PINJAM = 7      
    DENDA_PER_HARI = 1000 

    STATUS_DIPINJAM = "Dipinjam"
    STATUS_DIKEMBALIKAN = "Dikembalikan"

    def __init__(self, id_peminjaman, anggota, buku, tanggal_pinjam):
        self.__id_peminjaman = id_peminjaman
        self.__anggota = anggota
        self.__buku = buku
        self.__tanggal_pinjam = tanggal_pinjam
        self.__tanggal_kembali = None
        self.__status = "Belum diproses"

    def get_id(self):
        return self.__id_peminjaman

    def get_anggota(self):
        return self.__anggota

    def get_buku(self):
        return self.__buku

    def get_status(self):
        return self.__status

    def get_tanggal_pinjam(self):
        return self.__tanggal_pinjam

    def get_tanggal_kembali(self):
        return self.__tanggal_kembali

    def proses_pinjam(self):
        """Kurangi stok buku dan tandai transaksi sebagai Dipinjam."""
        self.__buku.kurangi_stok()
        self.__status = self.STATUS_DIPINJAM

    def proses_pengembalian(self, tanggal_kembali):
        """Tambah stok, tandai Dikembalikan, kembalikan nilai denda."""
        if self.__status != self.STATUS_DIPINJAM:
            raise ValueError("Buku ini tidak sedang dipinjam")
        self.__tanggal_kembali = tanggal_kembali
        self.__buku.tambah_stok()
        self.__status = self.STATUS_DIKEMBALIKAN
        return self.hitung_denda()

    def hitung_denda(self):
        """Denda = hari terlambat x DENDA_PER_HARI."""
        if self.__tanggal_kembali is None:
            return 0
        batas = self.__tanggal_pinjam + timedelta(days=self.LAMA_PINJAM)
        hari_terlambat = (self.__tanggal_kembali - batas).days
        return max(0, hari_terlambat) * self.DENDA_PER_HARI

    def tampilkan_detail(self):
        print(f"ID Peminjaman : {self.__id_peminjaman}")
        print(f"Anggota       : {self.__anggota.get_nama()}")
        print(f"Buku          : {self.__buku.get_judul()}")
        print(f"Tgl Pinjam    : {self.__tanggal_pinjam}")
        print(f"Tgl Kembali   : {self.__tanggal_kembali or '-'}")
        print(f"Status        : {self.__status}")
