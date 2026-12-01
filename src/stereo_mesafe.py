import cv2
import numpy as np

kernel = np.ones((3, 3), np.uint8)  # filtre için uint8 veri tipinde boş bir kernel oluşturduk.

CamR = cv2.VideoCapture(2)   # Sağ Kamera
CamL = cv2.VideoCapture(1)   # Sol Kamera

fotograf_sayisi = 68
chessboard_satir = 9
chessboard_sutun = 6


# KOORDİNAT TESPİT EDİCİ VE MESAFE ÖLÇÜCÜ FONKSİYON-------------------------------
def fare_koordinat_bulucu(event, x, y, flags, param):
    if event == cv2.EVENT_LBUTTONDBLCLK:
        ortalama = 0
        for u in range(-1, 2):  # Mesafeyi ölçebilmek için tıklanılan pikselin çevresindeki 3x3'lük matrisin
            for v in range(-1, 2):  # ortalaması alınır, bu sebeple 9'a bölüyoruz.
                ortalama += disp[y + u, x + v]  # y ve x koordinatlarının komşularına gitmemizi sağladık.
        ortalama = ortalama / 9

        mesafe = -593.97 * ortalama ** (3) + 1506.8 * ortalama ** (2) - 1373.1 * ortalama + 522.06
        mesafe = np.around(mesafe * 0.01, decimals=2)  # ondalık sayıya yuvarladık
        mesafe = mesafe / 1.9  # biz hesapladık, kendi kalibrasyonumuz
        print('Mesafe: ' + str(mesafe) + ' metre.')
# ------------------------------------------------------------------------------


# GÖRÜNTÜDE YER ALAN GÜRÜLTÜLERİN DÜZELTİLMESİ İÇİN GEREKLİ KALİBRASYON DEĞİŞKENLERİ----

# Eğitim Sonlandırma Kriterleri
kriter = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001)  # eğitim algoritmasının ne zaman duracağını belirtir
kriter_stereo = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001)

# Satranç Tahtası Obje Noktalarının Belirlenmesi (iç köşe sayısı: satır x sütun)
objp = np.zeros((chessboard_satir * chessboard_sutun, 3), np.float32)
objp[:, :2] = np.mgrid[0:chessboard_satir, 0:chessboard_sutun].T.reshape(-1, 2)

# Obje ve Resim Noktaları İçin Boş Diziler Oluşturuyoruz
objpoints = []   # Gerçek uzayda yer alan 3D noktalar için boş dizi
imgpointsR = []  # 2D Sağ Resimde yer alan noktalar için
imgpointsL = []  # 2D Sol Resimde yer alan noktalar için

print('Kamera Kalibrasyonu Başlatılıyor')
# ------------------------------------------------------------------------------

# Daha önceden kaydettiğimiz görüntüleri çağırıyoruz.-------------------------------
for i in range(0, fotograf_sayisi):  # Bu bölüme çekilen görüntülerin, sıfırdan başlayarak kaç adet olduğu yazılmalıdır.
    print(str(i))
    t = str(i)
    ChessImaR = cv2.imread('chessboard-R' + t + '.png', 0)  # Sağ Resim
    ChessImaL = cv2.imread('chessboard-L' + t + '.png', 0)  # Sol Resim
    retR, cornersR = cv2.findChessboardCorners(ChessImaR,
                                               (chessboard_satir, chessboard_sutun), None)  # Sağ ve Sol görüntüler için köşeler
    retL, cornersL = cv2.findChessboardCorners(ChessImaL,
                                               (chessboard_satir, chessboard_sutun), None)
    if (True == retR) & (True == retL):
        objpoints.append(objp)
        cv2.cornerSubPix(ChessImaR, cornersR, (11, 11), (-1, -1), kriter)
        cv2.cornerSubPix(ChessImaL, cornersL, (11, 11), (-1, -1), kriter)
        imgpointsR.append(cornersR)
        imgpointsL.append(cornersL)
# ------------------------------------------------------------------------------

# SAĞ ve SOL KAMERA KALİBRASYONU İÇİN PARAMETRELERİN ELDESİ-------------------------
retR, mtxR, distR, rvecsR, tvecsR = cv2.calibrateCamera(objpoints,  # SAĞ KAMERA BOZULMA KALİBRASYONU
                                                        imgpointsR,
                                                        ChessImaR.shape[::-1], None, None)
hR, wR = ChessImaR.shape[:2]  # Görüntünün boyutları alınır
OmtxR, roiR = cv2.getOptimalNewCameraMatrix(mtxR, distR, (wR, hR), 1, (wR, hR))


retL, mtxL, distL, rvecsL, tvecsL = cv2.calibrateCamera(objpoints,  # SOL KAMERA BOZULMA KALİBRASYONU
                                                        imgpointsL,
                                                        ChessImaL.shape[::-1], None, None)
hL, wL = ChessImaL.shape[:2]
OmtxL, roiL = cv2.getOptimalNewCameraMatrix(mtxL, distL, (wL, hL), 1, (wL, hL))
# ------------------------------------------------------------------------------
print('Kamera Kalibrasyonları Tamamlandı. Stereo Kalibrasyonuna Geçiliyor.')

# ***************************** STEREO KALİBRASYONU *****************************
# stereoCalibrate fonksiyonu ile kameraların stereo kalibrasyonu yapılır.-----------
flags = 0
flags |= cv2.CALIB_FIX_INTRINSIC
retS, MLS, dLS, MRS, dRS, R, T, E, F = cv2.stereoCalibrate(objpoints,
                                                          imgpointsL,
                                                          imgpointsR,
                                                          mtxL,
                                                          distL,
                                                          mtxR,
                                                          distR,
                                                          ChessImaR.shape[::-1],
                                                          criteria=kriter_stereo,
                                                          flags=flags)
# ------------------------------------------------------------------------------

# Stereo Düzeltme------------------------------------------------------------------
rectify_scale = 0  # Düzeltme skalası. 0 seçili ise resim kırpılmış, 1 seçili ise resim kırpılmamıştır.
RL, RR, PL, PR, Q, roiL, roiR = cv2.stereoRectify(MLS, dLS, MRS, dRS,  # İki kameranın epipolar çizgilerini aynı hizaya getirir
                                                  ChessImaR.shape[::-1], R, T,
                                                  alpha=rectify_scale, newImageSize=(0, 0))  # alfa: 0=kırpılmış, 1=kırpılmamış

# Bozulmayı gidermek için kullanılan düzeltme fonksiyonu
Left_Stereo_Map = cv2.initUndistortRectifyMap(MLS, dLS, RL, PL,
                                              ChessImaR.shape[::-1], cv2.CV_16SC2)  # cv2.CV_16SC2 bu formatta daha hızlıdır
Right_Stereo_Map = cv2.initUndistortRectifyMap(MRS, dRS, RR, PR,
                                               ChessImaR.shape[::-1], cv2.CV_16SC2)
# ------------------------------------------------------------------------------

# StereoSGBM oluşturuyoruz.
window_size = 3
min_disp = 2
num_disp = 130 - min_disp
stereo = cv2.StereoSGBM_create(minDisparity=min_disp,  # Eşitsizlik haritasını çıkartmak için kullanılır.
                               numDisparities=num_disp,
                               blockSize=window_size,
                               uniquenessRatio=10,
                               speckleWindowSize=100,
                               speckleRange=32,
                               disp12MaxDiff=5,
                               P1=8 * 3 * window_size ** 2,
                               P2=32 * 3 * window_size ** 2)
# ------------------------------------------------------------------------------

# Filtrelenmiş görüntü için sağ kamera eşleyicisi
stereoR = cv2.ximgproc.createRightMatcher(stereo)

# WLS FİLTRE PARAMETRELERİ--------------------------------------------------------
lmbda = 80000  # Bu değer ne kadar büyükse o kadar çok nesne ayırt edilebilir.
sigma = 1.8    # Tespit edilen nesnelerin kenar çizgi hassasiyetleri belirlenir.
visual_multiplier = 1.0

wls_filter = cv2.ximgproc.createDisparityWLSFilter(matcher_left=stereo)  # WLS Filtre oluşturma
wls_filter.setLambda(lmbda)
wls_filter.setSigmaColor(sigma)
# ------------------------------------------------------------------------------

# ************************* STEREO GÖRÜNTÜLEME BAŞLATMA *************************
print('Stereo Görüntüleme Başlatılıyor')

while True:
    retR, frameR = CamR.read()  # Kamera görüntülerinin saklandığı değişkenler.
    retL, frameL = CamL.read()

    # Görüntü üzerinde, döndürme ve hizalama düzeltmeleri işlenir.--------------
    Left_iyi = cv2.remap(frameL, Left_Stereo_Map[0], Left_Stereo_Map[1], cv2.INTER_LANCZOS4, cv2.BORDER_CONSTANT, 0)
    # Daha önceden hazırlamış olduğumuz düzeltme parametreleri sayesinde
    # kamera görüntüsü düzeltilir.
    Right_iyi = cv2.remap(frameR, Right_Stereo_Map[0], Right_Stereo_Map[1], cv2.INTER_LANCZOS4, cv2.BORDER_CONSTANT, 0)
    # --------------------------------------------------------------------------

    grayR = cv2.cvtColor(Right_iyi, cv2.COLOR_BGR2GRAY)
    grayL = cv2.cvtColor(Left_iyi, cv2.COLOR_BGR2GRAY)

    # Derinlik Görüntüsü İçin Stereo Hesaplama------------------------------------
    disp = stereo.compute(grayL, grayR)  # .astype(np.float32)/ 16 --> Stereo görüntü
    dispL = disp
    dispR = stereoR.compute(grayR, grayL)
    dispL = np.int16(dispL)
    dispR = np.int16(dispR)
    # --------------------------------------------------------------------------

    # WLS FİLTRE UYGULAMASI-------------------------------------------------------
    filteredImg = wls_filter.filter(dispL, grayL, None, dispR)
    filteredImg = cv2.normalize(src=filteredImg, dst=filteredImg, beta=0, alpha=255, norm_type=cv2.NORM_MINMAX)
    filteredImg = np.uint8(filteredImg)
    disp = ((disp.astype(np.float32) / 16) - min_disp) / num_disp  # Algılanan en uzak nesne için sıfıra sahip olmamızı sağlar
    # --------------------------------------------------------------------------
    # Daha hızlı çözümleme için görüntüyü yeniden boyutlandırma:
    # dispR = cv2.resize(disp, None, fx=0.7, fy=0.7, interpolation=cv2.INTER_AREA)

    # Sonuç Görsele Closing Filtre Uygulanması--------------------------------------
    closing = cv2.morphologyEx(disp, cv2.MORPH_CLOSE, kernel)  # Resimde yer alan küçük siyah boşlukları kapatarak gürültüyü
                                                               # engelleyen bir morfolojik işlemdir.
    # --------------------------------------------------------------------------

    # Görüntüleri Ocean Filtre ile Renklendirme
    dispc = (closing - closing.min()) * 255
    dispC = dispc.astype(np.uint8)  # Matrisin türünü float32'den uint8'e dönüştürmeliyiz. Çünkü cv2.imshow() uint8 destekler.
    disp_Color = cv2.applyColorMap(dispC, cv2.COLORMAP_OCEAN)
    filt_Color = cv2.applyColorMap(filteredImg, cv2.COLORMAP_OCEAN)
    # --------------------------------------------------------------------------

    # Sonuçlar----------------------------------------------------------------------
    cv2.imshow('Disparity', disp)
    cv2.imshow('Closing', closing)
    cv2.imshow('Color Depth', disp_Color)
    cv2.imshow('Filtered Color Depth', filt_Color)
    # --------------------------------------------------------------------------

    # Fare Tıklaması Fonksiyonu------------------------------------------------------
    cv2.setMouseCallback("Filtered Color Depth", fare_koordinat_bulucu, filt_Color)

    if (cv2.waitKey(1) & 0xFF) == ord(' '):
        break

CamR.release()
CamL.release()
cv2.destroyAllWindows()
