"""Dört notebook'un ortak ayarları: dosya yolları, özellik listeleri, veri okuma ve model matrisi."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

RANDOM_STATE = 42
ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"                    # ham CSV'ler
PROCESSED_DIR = DATA_DIR / "processed"      # notebook'ların ürettiği ara dosyalar
FIG_DIR = ROOT / "figures"
CLEAN_CSV = PROCESSED_DIR / "sarkilar_temiz.csv"

DECADE_ORDER = ["60s", "70s", "80s", "90s", "00s", "10s"]
AUDIO_FEATURES = ["danceability", "energy", "loudness", "speechiness", "acousticness",
                  "instrumentalness", "liveness", "valence", "tempo", "duration_min"]
NUM_FEATURES = AUDIO_FEATURES + ["chorus_hit", "sections"]
CAT_FEATURES = ["key", "mode", "time_signature"]

HIT_COLOR, FLOP_COLOR = "tab:green", "tab:gray"


def setup():
    """Grafik görünümü ve klasörler."""
    sns.set_theme(style="whitegrid")
    plt.rcParams["figure.dpi"] = 110
    pd.set_option("display.max_colwidth", 90)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(exist_ok=True)


def savefig(name):
    """Grafiği figures/ klasörüne kaydeder."""
    plt.savefig(FIG_DIR / f"{name}.png", bbox_inches="tight", dpi=110)


def load_clean():
    """01 numaralı notebook'un ürettiği temiz veriyi okur."""
    if not CLEAN_CSV.exists():
        raise FileNotFoundError("Temiz veri yok. Önce 01_veri_hazirlama_ve_kesif.ipynb çalıştırılmalı.")
    # keep_default_na=False: "NA" ya da "None" adlı şarkı/sanatçılar eksik değer sanılmasın
    df = pd.read_csv(CLEAN_CSV, keep_default_na=False)
    df["decade"] = pd.Categorical(df["decade"], categories=DECADE_ORDER, ordered=True)
    return df


def model_matrix(df, with_decade=True):
    """Sayısal özellikler + one-hot kategorikler (+ istenirse on yıl sırası 0-5)."""
    X = pd.concat([df[NUM_FEATURES],
                   pd.get_dummies(df[CAT_FEATURES].astype(str), prefix=CAT_FEATURES, dtype=int)], axis=1)
    if with_decade:
        X["decade_no"] = df["decade"].cat.codes.astype(int)
    return X


def artist_split(df):
    """%80 eğitim / %20 test. Bir sanatçının tüm şarkıları tek tarafta kalır."""
    from sklearn.model_selection import StratifiedGroupKFold
    cv = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
    return next(cv.split(df, df["target"], groups=df["ana_sanatci"]))
