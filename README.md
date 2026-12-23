# 🎵 HitMusic: Hit Şarkıların Veri Madenciliği

1960–2019 yılları arasındaki yaklaşık 39 bin şarkının Spotify ses özelliklerinden yola çıkarak **bir şarkıyı hit yapan şeyin ne olduğunu** ve **bu formülün on yıllar içinde nasıl değiştiğini** inceleyen bir veri madenciliği projesi.

## Araştırma soruları

1. **Keşif:** Şarkılar etiket kullanılmadan hangi gruplara ayrılıyor, hangi grupta hit oranı yüksek?
2. **Örüntü:** Hangi özellik birliktelikleri hit ya da flop ile birlikte görülüyor?
3. **Tahmin:** Hit olmak ses özelliklerinden ne kadar iyi tahmin edilebilir?
4. **Zaman:** Hit formülü 1960'lardan 2010'lara nasıl değişti?

## Proje yapısı

Analiz, sırayla çalıştırılan dört notebook'a bölünmüştür. Notebook'lar, öncekilerin `data/processed/` klasörüne yazdığı dosyaları okur.

```
notebooks/
├── ortak.py                              Ortak ayarlar: dosya yolları, özellik listeleri, yardımcı fonksiyonlar
├── 01_veri_hazirlama_ve_kesif.ipynb      Veri bütünleştirme, kalite raporu, temizleme, EDA, istatistiksel testler
├── 02_kumeleme_ve_kurallar.ipynb         Dönüşüm, PCA, K-Means, hiyerarşik kümeleme, DBSCAN, birliktelik kuralları
├── 03_model_egitimi.ipynb                7 sınıflandırıcının karşılaştırılması, güven aralıkları, hata analizi
└── 04_zaman_yanlilik_ve_yorum.ipynb      Zaman içinde değişim, etiket yanlılığı, SHAP ve sonuç
figures/                                  Notebook'ların ürettiği grafikler (01_…, 02_… önekli)
data/                                     Ham ve ara veriler (depoda yok, notebook'lar üretir)
```

| Notebook | Girdi | Çıktı |
|---|---|---|
| 01 | Ham CSV'ler (yoksa Kaggle'dan indirilir) | `data/processed/sarkilar_temiz.csv` |
| 02 | `sarkilar_temiz.csv` | `data/processed/kumeler.csv` |
| 03 | `sarkilar_temiz.csv` | `data/processed/xgb_parametreleri.json` |
| 04 | Yukarıdaki üç dosya | Sonuç tabloları ve grafikler |

## Veri seti

[The Spotify Hit Predictor Dataset (1960–2019)](https://www.kaggle.com/datasets/theoverman/the-spotify-hit-predictor-dataset), Kaggle.

- Her on yıl için bir CSV, toplam 41.106 şarkı
- `target`: 1 = Billboard Hot 100'e girmiş (hit), 0 = flop
- Veri dosyaları depoda yer almaz; 01 numaralı notebook veriyi `kagglehub` ile indirir.

**Temizleme sonrası 38.992 şarkı** kaldı. Aynı şarkının farklı sürümleri (remaster, "feat." yazımı) sanatçı ve şarkı adıyla eşleştirildi; etiketi çelişen kayıtlar, imkânsız değerler ve gizli eksik değerler (`chorus_hit = 0`) çıkarıldı. Silinenlerin çoğu (1.553) tekrar eden şarkılar.

## Yöntemler

| Aşama | Yöntem | Notebook |
|---|---|---|
| Veri bütünleştirme ve temizleme | Sürüm eşleştirme ile tekrar tespiti, etiket çelişkisi, gizli eksik değer analizi | 01 |
| Keşifsel analiz | Mann-Whitney U (Bonferroni düzeltmeli), rank-biserial etki büyüklüğü, mutual information | 01 |
| Veri dönüşümü | Log dönüşümü, z-skor (min-max ve ondalık ile karşılaştırmalı), eşit derinlikli ayrıklaştırma | 02 |
| Boyut indirgeme | PCA | 02 |
| Kümeleme | K-Means (silhouette, Davies-Bouldin, ARI kararlılığı), hiyerarşik kümeleme, DBSCAN | 02 |
| Birliktelik kuralları | Apriori, FP-Growth; gereksiz kural süzgeci ve ayrı veride sınama | 02 |
| Sınıflandırma | Dummy, Naive Bayes, kNN, Logistic Regression, Decision Tree, Random Forest, XGBoost | 03 |
| Değerlendirme | Sanatçıya göre gruplu bölme, çapraz doğrulama, bootstrap güven aralığı | 03 |
| Yorumlama | Zamansal genelleme, etiket yanlılığı deneyleri, SHAP | 04 |

## Öne çıkan bulgular

### 1. Kümeleme: hit oranı gruptan gruba çok değişiyor

| Küme | Şarkı | Hit oranı |
|---|---|---|
| Dans & pozitif | 14.462 | **%72** |
| Akustik & yumuşak | 10.668 | %52 |
| Enerjik & yüksek sesli | 9.160 | %41 |
| Enstrümantal & sakin | 4.702 | **%7** |

k = 4 hem kararlı (ARI 0,99) hem yorumlanabilir. Grupların sınırları ise keskin değil (silhouette 0,14).

![Küme profilleri](figures/02_kume_profilleri.png)

### 2. Birliktelik kuralları

Süzgeçlerden sonra 106 HIT ve 77 FLOP kuralı kaldı. Kuralların confidence değeri, bulunurken kullanılmayan %30'luk veride de neredeyse aynı (ortalama fark 0,01).

- En güçlü HIT kuralı: `acousticness=düşük + danceability=yüksek + vokalli → HIT` (confidence 0,80, lift 1,57)
- En güçlü FLOP kuralı: `enstrümantal + valence=düşük → FLOP` (confidence 0,98, lift 2,00)

### 3. Sınıflandırma

Eğitim ve test setinde ortak sanatçı yok; model hiç görmediği sanatçıların şarkılarıyla sınanıyor.

| Model | Çapraz doğrulama AUC |
|---|---|
| Dummy (karşılaştırma) | 0,500 |
| Naive Bayes | 0,779 |
| Logistic Regression | 0,806 |
| kNN | 0,809 |
| Decision Tree | 0,832 |
| Random Forest | 0,868 |
| **XGBoost** | **0,878** |

**XGBoost test sonucu:** AUC 0,893 (%95 güven aralığı 0,877–0,908), accuracy 0,824, macro F1 0,824. Random Forest'tan farkı küçük ama anlamlı (güven aralığı +0,009 ile +0,017 arası).

![SHAP özeti](figures/04_shap_ozet.png)

### 4. Zaman içinde değişim

Hit şarkılar daha enerjik, daha yüksek sesli, daha az akustik ve daha az neşeli hale geldi. Flop'lar da benzer yönde değiştiği için bunun bir kısmı müziğin genel değişimi.

![Trendler](figures/04_trendler.png)

Geçmiş (60-70-80'ler) ile eğitilen model gelecek dönemi 0,80 AUC ile tahmin ederken, o dönemin kendi verisiyle eğitilen model 0,91'e ulaşıyor. Yakın on yıllar birbirini iyi, uzak on yıllar kötü tahmin ediyor.

![Zamansal genelleme matrisi](figures/04_zamansal_genelleme.png)

### 5. Etiket yanlılığı

Veri setinin açıklamasına göre flop şarkılar **ana akım dışı ya da avangart türlerden** seçilmiş.

| Deney | AUC |
|---|---|
| Tüm özellikler, tüm şarkılar | 0,883 |
| Tür göstergesi dört özellik çıkarılınca | 0,838 |
| Yalnızca ana akıma benzeyen şarkılar | 0,817 |

Başarının bir kısmı "hit mi?" değil, "ana akım mı?" sorusundan geliyor. Yine de 0,817 şanstan (0,50) çok yüksek; ses özellikleri gerçek bir sinyal taşıyor.

## Sınırlılıklar

- Flop'lar rastgele seçilmemiş; sonuçlar "listeye giremeyen tüm şarkılar" için genellenemez.
- "Hit" ikili bir etiket: listede bir hafta kalan şarkı ile aylarca bir numara olan şarkı aynı sayılıyor.
- Sanatçının ünü, tanıtım bütçesi ve sosyal medya veride yok.
- Bulgular ilişki gösterir, neden-sonuç değil.

## Çalıştırma

```bash
git clone https://github.com/Keyps-1/HitMusic.git
cd HitMusic
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt ipykernel
```

macOS / Linux'ta son satır: `.venv/bin/python -m pip install -r requirements.txt ipykernel`

Ardından VS Code'da (Python ve Jupyter eklentileri kurulu olmalı):

1. `notebooks/` klasöründeki notebook'ları **01 → 02 → 03 → 04** sırasıyla aç.
2. Her birinde sağ üstten çekirdek olarak **`.venv`** ortamını seç.
3. **Run All** ile çalıştır.

01 numaralı notebook veriyi Kaggle'dan otomatik indirir. Sıra atlanırsa sonraki notebook'lar "Temiz veri yok" hatası verir.
