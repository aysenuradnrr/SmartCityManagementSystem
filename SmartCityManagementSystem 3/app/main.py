import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

MODULE_DEMOS = {
    "1": ("Trafik Yönetimi", BASE_DIR / "modules" / "traffic" / "demo.py"),
    "2": ("Acil Durum Yönetimi", BASE_DIR / "modules" / "emergency" / "demo.py"),
    "3": ("Altyapı/Utilities Yönetimi", BASE_DIR / "modules" / "utilities" / "main.py"),
}


def run_demo(selection: str) -> None:
    title, demo_path = MODULE_DEMOS[selection]

    if not demo_path.exists():
        print(f"[HATA] Demo dosyası bulunamadı: {demo_path}")
        return

    print(f"\n=== {title} Demosu Başlatılıyor ===\n")

    try:
        subprocess.run(
            [sys.executable, demo_path.name],
            cwd=demo_path.parent,
            check=True,
        )
    except subprocess.CalledProcessError as exc:
        print(f"[HATA] Demo çalıştırılırken sorun oluştu (exit code {exc.returncode}).")
    except KeyboardInterrupt:
        print("\n[!] Demo kullanıcı tarafından sonlandırıldı.")


def main() -> None:
    while True:
        print("\n" + "═" * 60)
        print("   AKILLI ŞEHİR YÖNETİM SİSTEMİ - ANA PANEL")
        print("═" * 60)
        print(" [1] Trafik Yönetimi Modülü")
        print(" [2] Acil Durum Yönetimi Modülü")
        print(" [3] Altyapı (Utilities) Modülü")
        print(" [0] Çıkış")

        secim = input("\nSeçiminiz: ").strip()

        if secim in MODULE_DEMOS:
            run_demo(secim)
            input("\nAna menüye dönmek için [Enter] tuşlayın...")
        elif secim == "0":
            print("Ana panel kapatılıyor...")
            break
        else:
            print("Geçersiz seçim, lütfen 0-3 arasında bir değer girin.")


if __name__ == "__main__":
    main()
