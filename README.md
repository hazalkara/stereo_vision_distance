# Stereo Görüş ile Mesafe Tespiti

## Proje Hakkında

Bu projede, iki USB kameradan oluşturulan ev yapımı bir stereo kamera ile kameranın gördüğü bir cismin kameraya olan uzaklığı ölçülmüştür. Lazer, kızılötesi ya da ultrasonik sensörlerle yapılan aktif ölçümden farklı olarak stereo görüş pasif bir yöntemdir: ortama sinyal gönderilmez, iki kameradan alınan görüntüler arasındaki farktan (eşitsizlik, *disparity*) derinlik bilgisi hesaplanır.

Kameralar ayrı ayrı ve birlikte kalibre edilmiş, görüntüler epipolar çizgiler hizalanacak şekilde düzeltilmiş, StereoSGBM ile eşitsizlik haritası çıkarılmış ve WLS filtresiyle iyileştirilmiştir. Derinlik görüntüsü üzerinde çift tıklanan noktanın kameraya uzaklığı metre cinsinden hesaplanmaktadır. Çalışma sonucunda cisimlerin kameraya olan mesafesi **yaklaşık 3 cm hassasiyetle** ölçülebilmiştir.

<p align="center">
  <img src="docs/images/kamera_yerlesim_semasi.png" width="50%" alt="Stereo kamera yerleşim şeması">
  <img src="docs/images/stereo_kamera.jpg" width="40%" alt="Stereo kamera düzeneği">
</p>
<p align="center"><i>Stereo kamera yerleşim şeması (solda) ve kurulan düzenek (sağda); kameralar arası mesafe 110 mm</i></p>

## Yöntem

### 1. Kamera Modeli

İğne deliği (*pinhole*) modelinde, odak uzaklığı $`f`$ olan bir kamerada, kameradan $`Z`$ uzaklığında bulunan $`X`$ boyutundaki bir nesnenin görüntü düzlemindeki izdüşümü $`x`$, benzer üçgenlerden (Thales teoremi) elde edilir. Eksi işareti görüntünün ters çevrilmesinden gelir:

```math
-x = f\,\frac{X}{Z} \qquad\qquad (1)
```

Mercek optik eksene tam olarak ortalanmadığından asal nokta kaymaları $`c_x, c_y`$; piksellerin kare olmamasından dolayı da her eksen için ayrı odak uzaklıkları $`f_x, f_y`$ tanımlanır. Uzaydaki $`(X, Y, Z)`$ noktasının görüntüdeki konumu:

```math
x_{screen} = f_x\left(\frac{X}{Z}\right) + c_x, \qquad y_{screen} = f_y\left(\frac{Y}{Z}\right) + c_y \qquad\qquad (2)
```

Homojen koordinatlarda bu izdüşüm, kameranın iç parametre (*intrinsic*) matrisi $`M`$ ile ifade edilir:

```math
q = M\,Q, \qquad
q = \begin{bmatrix} x \\ y \\ w \end{bmatrix}, \quad
M = \begin{bmatrix} f_x & 0 & c_x \\ 0 & f_y & c_y \\ 0 & 0 & 1 \end{bmatrix}, \quad
Q = \begin{bmatrix} X \\ Y \\ Z \end{bmatrix} \qquad\qquad (3)
```

### 2. Lens Bozulması ve Kamera Kalibrasyonu

Merceğin şeklinden kaynaklanan **radyal bozulma** optik merkezde sıfırdır ve kenarlara doğru artar. Taylor açılımının ilk üç terimiyle modellenir ($`r^2 = x^2 + y^2`$):

```math
x_{corr} = x\,(1 + k_1 r^2 + k_2 r^4 + k_3 r^6), \qquad
y_{corr} = y\,(1 + k_1 r^2 + k_2 r^4 + k_3 r^6) \qquad\qquad (4)
```

Merceğin görüntü sensörüne tam paralel yerleştirilmemesinden kaynaklanan **teğetsel bozulma** ise $`p_1, p_2`$ parametreleriyle modellenir:

```math
x_{corr} = x + \left[\,2p_1 xy + p_2\,(r^2 + 2x^2)\,\right], \qquad
y_{corr} = y + \left[\,p_1\,(r^2 + 2y^2) + 2p_2 xy\,\right] \qquad\qquad (5)
```

Her kamera için $`M`$ ve bozulma vektörü $`\mathbf{d} = (k_1, k_2, p_1, p_2, k_3)`$, satranç tahtası köşelerinin ($`Q_j`$) farklı pozlardaki ($`R_i, \mathbf{t}_i`$) gözlemlerinden ($`q_{ij}`$), yeniden izdüşüm hatasını en küçükleyecek şekilde kestirilir (`cv2.calibrateCamera`):

```math
\min_{M,\,\mathbf{d},\,R_i,\,\mathbf{t}_i} \; \sum_{i}\sum_{j} \left\| \, q_{ij} - \pi\!\left(M, \mathbf{d}, R_i, \mathbf{t}_i, Q_j\right) \right\|^2 \qquad\qquad (6)
```

### 3. Stereo Kalibrasyon ve Epipolar Düzeltme

Stereo kalibrasyonda (`cv2.stereoCalibrate`) iç parametreler sabit tutularak iki kamera arasındaki dönme matrisi $`R`$ ve öteleme vektörü $`T`$ hesaplanır. Bir $`P`$ noktasının sol ve sağ kamera koordinat sistemlerindeki karşılıkları arasındaki ilişki:

```math
P_r = R\,P_l + T \qquad\qquad (7)
```

Epipolar geometride, ilk görüntüdeki bir noktaya karşılık gelen nokta, ikinci görüntüde bir doğru (epipolar doğru) üzerinde bulunmak zorundadır. Bu doğru, ışın üzerinden seçilen iki noktanın ikinci görüntüdeki izdüşümleri $`p`$ ve $`q`$'nun çapraz çarpımıyla bulunur:

```math
\mathbf{l}' = \mathbf{p} \times \mathbf{q} \qquad\qquad (8)
```

Böylece eşleşen noktanın aranması tüm düzlem yerine tek bir boyuta indirgenir. **Bouguet algoritması** (`cv2.stereoRectify`) ile $`R`$ iki kameraya yarı yarıya paylaştırılır ($`r_l = R^{1/2}`$, $`r_r = R^{-1/2}`$) ve epipolü sonsuza taşıyan $`R_{rect}`$ matrisiyle birleştirilerek iki görüntü düzlemi eş düzlemli, epipolar doğrular ise yatay ve satır hizalı hale getirilir:

```math
R_l = R_{rect}\, r_l, \qquad R_r = R_{rect}\, r_r \qquad\qquad (9)
```

### 4. Üçgenleme

Düzeltilmiş (eş düzlemli) iki görüntüde $`P`$ noktası sol ve sağ görüntülerde aynı satırda, $`x_l`$ ve $`x_r`$ yatay konumlarında görünür. Bu iki konum arasındaki fark **eşitsizlik** (*disparity*) olarak adlandırılır ve kameralar arası mesafe (taban çizgisi) $`T`$ ile birlikte derinliği verir:

```math
d = x_l - x_r, \qquad Z = \frac{f\,T}{x_l - x_r} = \frac{f\,T}{d} \qquad\qquad (10)
```

Derinliğin eşitsizliğe göre türevi, ölçüm hassasiyetinin mesafeyle nasıl değiştiğini gösterir:

```math
\frac{\partial Z}{\partial d} = -\frac{f\,T}{d^2} \qquad\qquad (11)
```

Eşitsizlik sıfıra yaklaştıkça (uzak nesneler) küçük eşitsizlik hataları büyük mesafe hatalarına yol açar. Bu nedenle stereo sistemin derinlik çözünürlüğü kameraya yakın nesnelerde yüksektir.

### 5. Eşitsizlik Haritası (StereoSGBM)

Eşitsizlik haritası yarı global blok eşleştirme (SGBM) ile, piksel eşleştirme maliyetine komşu pikseller arasındaki eşitsizlik değişimlerini cezalandıran yumuşatma terimleri eklenmiş enerji fonksiyonunun en küçüklenmesiyle elde edilir:

```math
E(D) = \sum_{p} \Big( C(p, D_p) + \sum_{q \in N_p} P_1\,\mathbb{1}\big[\,|D_p - D_q| = 1\,\big] + \sum_{q \in N_p} P_2\,\mathbb{1}\big[\,|D_p - D_q| > 1\,\big] \Big) \qquad\qquad (12)
```

Projede blok boyutu $`w = 3`$, $`P_1 = 8 \cdot 3 \cdot w^2 = 216`$, $`P_2 = 32 \cdot 3 \cdot w^2 = 864`$, en küçük eşitsizlik $`d_{min} = 2`$ ve eşitsizlik aralığı $`N_d = 128`$ olarak seçilmiştir. OpenCV eşitsizliği 16 ile ölçeklenmiş tam sayı olarak döndürdüğünden harita şu şekilde normalize edilir:

```math
\hat{d} = \frac{D/16 - d_{min}}{N_d} \qquad\qquad (13)
```

### 6. WLS Filtresi

Eşitsizlik haritasındaki gürültü ve boşluklar, kenar koruyan ağırlıklı en küçük kareler (*Weighted Least Squares*) filtresiyle giderilir. Filtre, giriş haritası $`f`$'ye yakın kalırken referans görüntünün ($`G`$) kenarlarını koruyarak yumuşatılmış $`u`$ haritasını bulur:

```math
J(u) = \sum_{p} \Big( (u_p - f_p)^2 + \lambda \sum_{q \in N(p)} w_{p,q}(G)\,(u_p - u_q)^2 \Big) \qquad\qquad (14)
```

Burada $`\lambda`$ yumuşatma miktarını, $`w_{p,q}`$ ise referans görüntüdeki renk farkına ($`\sigma`$) bağlı ağırlıkları belirler. Projede $`\lambda = 80000`$ ve $`\sigma = 1.8`$ kullanılmış; sol ve sağ eşleyicilerden elde edilen haritalarla sol-sağ tutarlılık kontrolü yapılmıştır. Ardından küçük boşlukları kapatmak için $`3 \times 3`$ çekirdekle morfolojik *closing* uygulanmıştır.

### 7. Mesafe Hesabı

Derinlik görüntüsünde çift tıklanan $`(x, y)`$ pikselinin çevresindeki $`3 \times 3`$ bölgenin ortalama eşitsizliği alınır:

```math
\bar{d} = \frac{1}{9} \sum_{u=-1}^{1} \sum_{v=-1}^{1} \hat{d}\,(y + u,\; x + v) \qquad\qquad (15)
```

Bu değer, bilinen mesafelerde yapılan ölçümlerle deneysel olarak elde edilen üçüncü dereceden kalibrasyon eğrisiyle metreye çevrilir:

```math
Z\,[\mathrm{m}] = \frac{0.01}{1.9} \left( -593.97\,\bar{d}^{\,3} + 1506.8\,\bar{d}^{\,2} - 1373.1\,\bar{d} + 522.06 \right) \qquad\qquad (16)
```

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
