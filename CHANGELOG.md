# Changelog

Tüm önemli değişiklikler bu dosyada belgelenmektedir.

## [1.0.0] - 2026-02-26

### ✨ Eklenen Özellikler
- **Oracle Veritabanı Bağlantısı**: Host, port, service name, kullanıcı adı ve şifre ile Oracle DB bağlantısı
- **Bağlantı Yönetimi**: Bağlantıları kaydetme, düzenleme, silme ve test etme
- **SQL Sorgu Editörü**: Consolas fontu ile syntax-friendly sorgu yazım alanı
- **Excel Dışa Aktarım**: XlsxWriter ile büyük veri setlerini `.xlsx` formatında dışa aktarma (otomatik sayfa bölme)
- **CSV Dışa Aktarım**: Standart CSV formatında dışa aktarma desteği
- **Chunk Okuma**: 10K / 50K / 100K / 250K satırlık parçalar halinde veri okuma
- **İlerleme Takibi**: İşlenen satır sayısı, hız (satır/sn) ve geçen süre gösterimi
- **İptal Mekanizması**: Devam eden dışa aktarım işlemini iptal etme
- **Bağlantı Şifreleme**: Kaydedilen şifrelerin Base64 ile obfuscation'ı
- **Dark Mode UI**: Catppuccin Mocha temalı modern karanlık arayüz

### 🔄 İyileştirmeler (2026-02-26)
- **Yeni İşlem Butonu**: Export sonrası UI'ı sıfırlayarak hızlıca yeni işleme başlama
- **Başarı Dialogu**: Export tamamlandığında "Dosyayı Aç" ve "Yeni İşlem Başlat" seçenekleri
- **Bağlantı Dialog Penceresi**: Sol paneldeki bağlantı formu kaldırılarak temiz bir dialog penceresine taşındı
- **Bağlantı Butonları**: Ekle (➕), Düzenle (✏️), Sil (🗑️) ikonlu butonlar
- **Çift Tıklama Düzenleme**: Bağlantı listesinde çift tıklama ile düzenleme dialogu açılması
