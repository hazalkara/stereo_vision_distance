import numpy as np
import cv2

print('Kalibrasyonun başlatılması\n')
print('Görüntüyü kaydetmek için "s" tuşuna basın. Görüntüyü kaydetmeden bir sonraki görüntüye geçmek için "c" tuşuna basın')

id_image = 0

# İŞLEM İÇİN SONLANDIRMA KRİTERİ BELİRLENDİ
criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001)

# KAMERALARIN BAŞLATILMASI
CamR = cv2.VideoCapture(2)   # sağ kamera
CamL = cv2.VideoCapture(0)   # sol kamera

while True:
    retR, frameR = CamR.read()  # DIŞARIDAN ALINAN GÖRÜNTÜ MATRİS İÇİNDE TUTULUR
    retL, frameL = CamL.read()
    grayR = cv2.cvtColor(frameR, cv2.COLOR_BGR2GRAY)  # ALINAN GÖRÜNTÜLER SİYAH-BEYAZA ÇEVRİLİR
    grayL = cv2.cvtColor(frameL, cv2.COLOR_BGR2GRAY)

    # SATRANÇ TAHTASININ KÖŞELERİNİN TESPİTİ
    retR, cornersR = cv2.findChessboardCorners(grayR, (9, 6), None)  # SAĞ KAMERA İÇİN: SATRANÇ TAHTASININ KÖŞELERİNİ BULUR (9,6)LIK
    retL, cornersL = cv2.findChessboardCorners(grayL, (9, 6), None)  # SOL KAMERA İÇİN DE BULUNUR
    cv2.imshow('imgR', frameR)
    cv2.imshow('imgL', frameL)

    # HER İKİ KAMERADA DA KÖŞE NOKTASI TESPİT EDİLİRSE ÇİZDİR VE GÖSTER
    if (retR == True) & (retL == True):
        corners2R = cv2.cornerSubPix(grayR, cornersR, (11, 11), (-1, -1), criteria)  # KRİTERE GÖRE POZİSYON YENİDEN BELİRLENDİ
        corners2L = cv2.cornerSubPix(grayL, cornersL, (11, 11), (-1, -1), criteria)

        # ÇİZ VE GÖSTER
        cv2.drawChessboardCorners(grayR, (9, 6), corners2R, retR)
        cv2.drawChessboardCorners(grayL, (9, 6), corners2L, retL)
        cv2.imshow('VideoR', grayR)
        cv2.imshow('VideoL', grayL)

        if (cv2.waitKey(0) & 0xFF) == ord('s'):  # RESİMLERİ KAYDETMEK İÇİN "S" BASIN
            str_id_image = str(id_image)
            print('RESIM' + str_id_image + '  SAĞ VE SOL KAMERA İÇİN KAYDEDİLDİ')
            cv2.imwrite('chessboard-R' + str_id_image + '.png', frameR)  # PROGRAMIN OLDUĞU DOSYAYA KAYDEDİLDİ
            cv2.imwrite('chessboard-L' + str_id_image + '.png', frameL)
            id_image = id_image + 1
        else:
            print('RESİMLER KAYDEDİLEMEDİ')

    # PROGRAM SONLANDIRILDI (EĞER BOŞLUK TUŞUNA BASILIRSA)
    if (cv2.waitKey(1) & 0xFF) == ord(' '):
        break

# KAMERA VE TÜM PENCERELER KAPATILIR.
CamR.release()
CamL.release()
cv2.destroyAllWindows()
