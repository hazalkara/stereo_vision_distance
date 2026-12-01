# Stereo Görüş ile Mesafe Tespiti

> Ondokuz Mayıs Üniversitesi · Elektrik-Elektronik Mühendisliği · Görüntü İşleme dersi final projesi (Haziran 2022)

## Proje Hakkında

Bu projede, iki USB kameradan oluşturulan ev yapımı bir stereo kamera ile kameranın gördüğü bir cismin kameraya olan uzaklığı ölçülmüştür. Lazer, kızılötesi ya da ultrasonik sensörlerle yapılan aktif ölçümden farklı olarak stereo görüş pasif bir yöntemdir: ortama sinyal gönderilmez, iki kameradan alınan görüntüler arasındaki farktan (eşitsizlik, *disparity*) derinlik bilgisi hesaplanır.

Kameralar ayrı ayrı ve birlikte kalibre edilmiş, görüntüler epipolar çizgiler hizalanacak şekilde düzeltilmiş, StereoSGBM ile eşitsizlik haritası çıkarılmış ve WLS filtresiyle iyileştirilmiştir. Derinlik görüntüsü üzerinde çift tıklanan noktanın kameraya uzaklığı metre cinsinden hesaplanmaktadır. Çalışma sonucunda cisimlerin kameraya olan mesafesi **yaklaşık 3 cm hassasiyetle** ölçülebilmiştir.

<p align="center">
  <img src="docs/images/kamera_yerlesim_semasi.png" width="50%" alt="Stereo kamera yerleşim şeması">
  <img src="docs/images/stereo_kamera.jpg" width="40%" alt="Stereo kamera düzeneği">
</p>
<p align="center"><i>Stereo kamera yerleşim şeması (solda) ve kurulan düzenek (sağda); kameralar arası mesafe 110 mm</i></p>

## Yöntem

1. **Kamera kalibrasyonu:** Satranç tahtasının farklı açılardan çekilen görüntüleriyle her kameranın iç parametreleri ve lens bozulma katsayıları (radyal ve teğetsel) hesaplanır.
2. **Stereo kalibrasyon:** İki kamera arasındaki dönme (R) ve öteleme (T) bulunur.
3. **Stereo düzeltme:** Bouguet algoritmasıyla iki görüntü aynı düzleme taşınır ve epipolar çizgiler yatay hale getirilir. Böylece eşleşen noktaların aranması tek bir satıra indirgenir.
4. **Eşitsizlik haritası:** Yarı global eşleştirme (StereoSGBM) ile sol ve sağ görüntüler arasındaki piksel kayması hesaplanır. Mesafe, eşitsizlikle ters orantılıdır: *Z = f · T / (x<sub>l</sub> − x<sub>r</sub>)*.
5. **Filtreleme:** Eşitsizlik haritasına kenar koruyan WLS filtresi ve morfolojik closing uygulanır, sonuç ocean renk haritasıyla görselleştirilir.
6. **Mesafe ölçümü:** Tıklanan pikselin çevresindeki 3×3 bölgenin ortalama eşitsizliği, deneysel olarak elde edilen kalibrasyon eğrisiyle metreye çevrilir.

## Kalibrasyon

Kalibrasyon için iki kameradan eş zamanlı 68 görüntü çifti alınmıştır (9×6 iç köşeli satranç tahtası). `kalibrasyon_goruntu_al.py` her iki kamerada da köşeler algılandığında görüntüyü gösterir; uygun görüntüler `s` tuşuyla kaydedilir.

<p align="center">
  <img src="docs/images/kalibrasyon_1.jpg" width="45%" alt="Kalibrasyon görüntüsü">
  <img src="docs/images/kalibrasyon_2.jpg" width="45%" alt="Kalibrasyon görüntüsü">
</p>
<p align="center"><i>Kalibrasyon için iki kameradan alınan satranç tahtası görüntüleri</i></p>

<p align="center">
  <img src="docs/images/akis_kalibrasyon.png" width="40%" alt="Kalibrasyon görüntülerinin alınması akış şeması">
  <img src="docs/images/akis_ana_program.png" width="42%" alt="Ana program akış şeması">
</p>
<p align="center"><i>Kalibrasyon görüntülerinin alınması (solda) ve stereo görüş ana programı (sağda)</i></p>

## Sonuçlar

<p align="center">
  <img src="docs/images/sonuc_1.jpg" width="45%" alt="Test düzeneği ve derinlik görüntüsü">
  <img src="docs/images/sonuc_2.jpg" width="45%" alt="Derinlik görüntüsü üzerinde mesafe ölçümü">
</p>
<p align="center"><i>Test düzeneği ve gerçek zamanlı filtrelenmiş derinlik görüntüsü</i></p>

Yapılan testlerde kamera görüş alanındaki cisimlerin uzaklığı yaklaşık 3 cm hassasiyetle tespit edilmiştir. Daha yüksek çözünürlüklü kameralar ya da hazır stereo kamera modülleri kullanılarak hassasiyet artırılabilir.

## Kullanım

```bash
pip install -r requirements.txt
```

1. `src/kalibrasyon_goruntu_al.py` ile kalibrasyon görüntülerini alın (`s`: kaydet, `c`: geç, boşluk: çıkış). Görüntüler `chessboard-L<n>.png` / `chessboard-R<n>.png` olarak kaydedilir.
2. `src/stereo_mesafe.py` içindeki `fotograf_sayisi` değerini alınan görüntü çifti sayısına göre ayarlayın ve programı aynı klasörde çalıştırın.
3. "Filtered Color Depth" penceresinde bir noktaya çift tıklayın; mesafe konsola yazdırılır. Çıkmak için boşluk tuşuna basın.

Kamera indeksleri (`cv2.VideoCapture(...)`) kullanılan bilgisayara göre değiştirilmelidir. Mesafe dönüşümündeki katsayılar bu düzenek için deneysel olarak belirlenmiştir; farklı bir düzenekte yeniden hesaplanmalıdır.

## Repo Yapısı

```
src/
├── kalibrasyon_goruntu_al.py   Satranç tahtası görüntülerinin iki kameradan eş zamanlı alınması
└── stereo_mesafe.py            Kalibrasyon, stereo düzeltme, SGBM + WLS ve tıklanan noktaya mesafe ölçümü
docs/
└── images/                     README görselleri
```

## Kullanılan Teknolojiler

Python · OpenCV (calib3d, ximgproc) · NumPy

---

**[Hazal Kara](https://github.com/hazalkara)** · Akademik danışman: Dr. Öğr. Üyesi İdris Sancaktar
