# 🎵 HitMusic: Hit Şarkıların Veri Madenciliği

1960–2019 yılları arasındaki yaklaşık 41 bin şarkının Spotify ses özelliklerinden yola çıkarak **bir şarkıyı hit yapan şeyin ne olduğunu** ve **bu formülün on yıllar içinde nasıl değiştiğini** inceleyen bir veri madenciliği projesi.

Proje sadece sınıflandırmadan ibaret değil. Veri madenciliği sürecinin tüm aşamaları uygulanıyor: veri bütünleştirme, temizleme, keşifsel analiz, özellik seçimi, dönüşüm, PCA, kümeleme, birliktelik kuralları, sınıflandırma ve SHAP ile model yorumlama.

## Araştırma soruları

1. **Keşif:** Şarkılar etiket kullanılmadan hangi doğal gruplara ayrılıyor, hangi grupta hit oranı yüksek?
2. **Örüntü:** Hangi özellik kombinasyonları hit / flop olmakla birlikte görülüyor?
3. **Tahmin:** Bir şarkının hit olup olmayacağı ses özelliklerinden ne kadar iyi tahmin edilebilir?
4. **Zaman:** Hit formülü 1960'tan 2010'a nasıl değişti? Geçmişten öğrenen bir model geleceği tahmin edebilir mi?

## Veri seti

[The Spotify Hit Predictor Dataset (1960–2019)](https://www.kaggle.com/datasets/theoverman/the-spotify-hit-predictor-dataset), Kaggle.

- 6 CSV dosyası (her on yıl için bir dosya), toplam 41.106 şarkı, 19 sütun
- `target`: 1 = Billboard Hot 100'e girmiş (hit), 0 = flop
- Sınıflar tam dengeli (%50 / %50)
- Temizleme sonrası: **40.078 şarkı**

Veri dosyaları bu depoda yer almıyor; notebook veriyi `kagglehub` ile kendisi indiriyor.

## Yöntemler

| Aşama | Yöntem |
|---|---|
| Veri bütünleştirme | 6 CSV'nin birleştirilmesi |
| Veri temizleme | Tekrarlı ve etiketi çelişen kayıtlar, mantık dışı değerler, IQR analizi |
| Veri keşfi | EDA, Mann-Whitney U testi, korelasyon |
| Veri seçimi | Korelasyon filtresi, mutual information |
| Veri dönüşümü | Standardizasyon, one-hot, quantile tabanlı ayrıklaştırma |
| Boyut indirgeme | PCA |
| Kümeleme | K-Means, DBSCAN (Silhouette, Davies-Bouldin) |
| Birliktelik kuralları | Apriori, FP-Growth (Support, Confidence, Lift) |
| Sınıflandırma | Logistic Regression, Decision Tree, Random Forest, XGBoost |
| Yorumlama | SHAP, zamansal genelleme deneyi, etiket yanlılığı analizi |

## Öne çıkan bulgular

### 1. Etiketsiz kümeleme bile hit'leri ayırıyor

| Küme | Şarkı | Hit oranı |
|---|---|---|
| Dans & pozitif | 16.099 | **%69,7** |
| Akustik & yumuşak | 10.213 | %47,0 |
| Enerjik & hızlı | 9.607 | %40,0 |
| Enstrümantal & sakin | 4.159 | **%3,0** |

![Küme profilleri](figures/kume_profilleri.png)

### 2. Birliktelik kuralları

- En güçlü HIT kuralı: `danceability=yüksek + instrumentalness=düşük + loudness=yüksek → HIT` (confidence 0,84, lift 1,68)
- En güçlü FLOP kuralı: `danceability=düşük + instrumentalness=yüksek + mode=minör → FLOP` (confidence 0,95, lift 1,89)
- Kuralların çoğu 60'lardan 2010'lara doğru **güçleniyor**: hit formülü zamanla daha standart hale gelmiş.

![Kuralların on yıllara göre lift değeri](figures/kurallar_on_yillara_gore.png)

### 3. Sınıflandırma

| Model | Accuracy | F1 | ROC-AUC |
|---|---|---|---|
| Logistic Regression | 0,723 | 0,744 | 0,799 |
| Decision Tree | 0,753 | 0,764 | 0,829 |
| Random Forest | 0,789 | 0,800 | 0,863 |
| **XGBoost** | 0,785 | 0,797 | **0,866** |

Sanatçıya göre bölmede (GroupKFold) AUC sadece 0,862'den 0,857'ye düştü; model sanatçıları ezberlemiyor.

![SHAP özeti](figures/shap_ozet.png)

### 4. Zaman içinde değişim

Hit şarkılar 1960'tan 2010'a **daha enerjik, daha yüksek sesli, çok daha az akustik ve daha az neşeli** hale geldi.

![Trendler](figures/trendler.png)

Her on yılla eğitilen model en iyi kendi dönemini tahmin ediyor; dönemler arası mesafe arttıkça başarı düşüyor. Geçmiş (60-70-80'ler) ile eğitilen model gelecek dönemi 0,81 AUC ile tahmin ederken, o dönemin kendi verisiyle eğitilen model 0,91'e ulaşıyor.

![Zamansal genelleme matrisi](figures/zamansal_genelleme.png)

Vokalin (instrumentalness) önemi zamanla artarken, speechiness önemini neredeyse tamamen yitirdi:

![On yıllara göre SHAP önemleri](figures/on_yillara_gore_shap.png)

### 5. Etiket yanlılığı

Veri setinin README'sine göre flop şarkılar **ana akım dışı / avangart türlerden** ve o on yılda hiç hit'i olmayan sanatçılardan seçilmiş. Avangart göstergesi özellikler (instrumentalness, speechiness, acousticness, liveness) çıkarıldığında AUC 0,862'den 0,809'a düşüyor. Modelin başarısının bir kısmı "ana akım mı, değil mi?" ayrımından geliyor; gerçek hayatta yalnızca ana akım şarkılar arasında hit tahmini muhtemelen daha zor olur.

## Çalıştırma

**Google Colab (önerilen):** `hit_sarki_veri_madenciligi.ipynb` dosyasını Colab'da açıp hücreleri sırayla çalıştır. Veri Kaggle'dan otomatik indirilir.

**Yerelde:**

```bash
pip install -r requirements.txt
jupyter notebook hit_sarki_veri_madenciligi.ipynb
```

Veriyi elle indirdiysen, notebook'un 1. bölümündeki `DATA_DIR` değişkenine CSV'lerin bulunduğu klasörü yaz. Tüm notebook'un çalışması normal bir bilgisayarda yaklaşık 8–10 dakika sürer.

## Dosyalar

```
hit_sarki_veri_madenciligi.ipynb   Tüm analiz (çıktılar ve yorumlarla birlikte)
figures/                           README'deki grafikler
requirements.txt                   Gerekli Python kütüphaneleri
```
