import subprocess
import os
from colorama import init, Fore, Style
import time

# Colorama başlat (renkli terminal çıktıları için)
init(autoreset=True)

# Sabit indirme klasörü
OUTPUT_FOLDER = "/storage/emulated/0/Download"

def clear_screen():
    """Ekranı temizler (Termux uyumlu)."""
    os.system('clear')

def check_yt_dlp():
    """yt-dlp'nin yüklü olduğunu kontrol eder."""
    try:
        subprocess.run(["yt-dlp", "--version"], capture_output=True, check=True)
        return True
    except FileNotFoundError:
        print(Fore.RED + "Hata: yt-dlp yüklü değil!")
        print(Fore.YELLOW + "Lütfen terminalde şu komutu çalıştırın: pip install yt-dlp")
        return False

def check_download_folder():
    """Sabit indirme klasörünün varlığını kontrol eder ve oluşturur."""
    try:
        os.makedirs(OUTPUT_FOLDER, exist_ok=True)
        print(Fore.GREEN + f"İndirme klasörü: {OUTPUT_FOLDER}")
        return True
    except PermissionError:
        print(Fore.RED + f"Hata: {OUTPUT_FOLDER} klasörüne erişilemedi veya oluşturulamadı!")
        print(Fore.YELLOW + "Depolama izni verdiğinizden emin olun: termux-setup-storage")
        return False

def select_file():
    """Kullanıcıdan metin dosyası yolunu alır."""
    print(Fore.CYAN + f"TikTok video linklerinin olduğu metin dosyasının yolunu girin (ör: /storage/emulated/0/tiktok_links.txt)")
    print(Fore.YELLOW + "Boş bırakırsanız işlem iptal edilir.")
    file_path = input(Fore.CYAN + "Dosya yolu: ").strip()
    if file_path and os.path.isfile(file_path):
        print(Fore.GREEN + f"Seçilen dosya: {file_path}")
        return file_path
    else:
        print(Fore.RED + "Geçersiz veya mevcut olmayan dosya!")
        return None

def download_single_video():
    """Tek bir TikTok videosu indirir."""
    link = input(Fore.CYAN + "TikTok video linkini girin (ör: https://www.tiktok.com/@kullanici/video/123456789): ").strip()
    if link:
        print(Fore.YELLOW + "İndirme başlıyor...")
        cmd = ["yt-dlp", "-o", f"{OUTPUT_FOLDER}/%(uploader)s - %(title)s.%(ext)s", "--no-download-archive", "--verbose", "--ignore-errors", "--no-warnings", link]
        try:
            result = subprocess.run(cmd, check=True, capture_output=False, text=True, timeout=600)
            print(Fore.GREEN + f"{link} başarıyla {OUTPUT_FOLDER} klasörüne indirildi!")
        except subprocess.CalledProcessError as e:
            if e.returncode == 101:
                print(Fore.RED + f"Hata: yt-dlp çöktü (exit status 101). Video özel olabilir veya extractor hatası.")
                print(Fore.YELLOW + "Güncellemeyi dene: 'yt-dlp -U' veya internet bağlantısını kontrol et.")
            elif e.stderr and "Maximum number of downloads reached" in e.stderr:
                print(Fore.GREEN + f"Belirtilen sayıda video başarıyla indirildi, işlem tamamlandı!")
            elif e.stderr and "Unsupported URL" in e.stderr:
                print(Fore.RED + f"Hata: Geçersiz URL: {link}. Tek bir video linki girin.")
                print(Fore.YELLOW + "Doğru format: https://www.tiktok.com/@kullanici/video/123456789")
            else:
                print(Fore.RED + f"Hata: Video indirilemedi. Detay: {e.stderr or 'Bilinmeyen hata, stderr boş.'}")
                print(Fore.YELLOW + "Link yanlış olabilir, internet bağlantınızı kontrol edin veya 'yt-dlp -U' ile güncelleyin.")
        except FileNotFoundError:
            print(Fore.RED + "Hata: yt-dlp komutu bulunamadı. Lütfen 'pip install yt-dlp' yapın.")
        except subprocess.TimeoutExpired:
            print(Fore.RED + "Hata: İndirme zaman aşımına uğradı. İnternet bağlantınızı kontrol edin veya tekrar deneyin.")
    else:
        print(Fore.RED + "Geçersiz link!")

def download_profile_videos(username):
    """Bir kullanıcının belirtilen sayıda veya tüm TikTok videolarını indirir."""
    if not username:
        print(Fore.RED + "Geçersiz kullanıcı adı!")
        return

    # Virgül kontrolü: Birden fazla kullanıcı adı girilmişse hata ver
    if ',' in username:
        print(Fore.RED + "Hata: Bu seçenek sadece tek bir kullanıcı adı için geçerli! Birden fazla kullanıcı için lütfen 4'ü seçin.")
        print(Fore.YELLOW + "Örnek: @kullaniciadi (virgülsüz)")
        return

    username = username.strip().lstrip('@')
    profile_url = f"https://www.tiktok.com/@{username}"
    
    # Kullanıcıya özel alt klasör oluştur
    user_folder = os.path.join(OUTPUT_FOLDER, f"tiktok_{username}")
    try:
        os.makedirs(user_folder, exist_ok=True)
        print(Fore.GREEN + f"{username} için alt klasör oluşturuldu: {user_folder}")
    except PermissionError:
        print(Fore.RED + "Hata: Klasör oluşturulamadı. Depolama izni verdiğinizden emin olun: termux-setup-storage")
        return
    
    # Video sayısı sor
    max_videos = input(Fore.CYAN + "Kaç video indireceksin? (ör: 50, 100, 200; tümü için Enter): ").strip()
    if max_videos and not max_videos.isdigit():
        print(Fore.RED + "Hata: Geçerli bir sayı girin (ör: 50, 100) veya tümü için Enter'a basın!")
        return
    max_videos = int(max_videos) if max_videos else None
    
    print(Fore.YELLOW + f"{username} kullanıcısının videoları indiriliyor (URL: {profile_url})...")
    cmd = ["yt-dlp", profile_url, "-o", f"{user_folder}/%(title)s.%(ext)s", "--no-download-archive", "--verbose", "--ignore-errors", "--no-warnings"]
    if max_videos:
        cmd.extend(["--max-downloads", str(max_videos)])
    try:
        result = subprocess.run(cmd, check=True, capture_output=False, text=True, timeout=1800)  # 30 dk timeout
        print(Fore.GREEN + f"{username} kullanıcısının {max_videos or 'tüm'} videoları {user_folder} klasörüne indirildi!")
    except subprocess.CalledProcessError as e:
        if e.returncode == 101:
            print(Fore.RED + f"Hata: yt-dlp çöktü (exit status 101). Kullanıcı videoları özel olabilir veya extractor hatası.")
            print(Fore.YELLOW + "Güncellemeyi dene: 'yt-dlp -U' veya internet bağlantısını kontrol et.")
        elif e.stderr and "Maximum number of downloads reached" in e.stderr:
            print(Fore.GREEN + f"{max_videos} video başarıyla indirildi, işlem tamamlandı!")
        elif e.stderr and "Unsupported URL" in e.stderr:
            print(Fore.RED + f"Hata: Geçersiz kullanıcı adı: @{username}. Kullanıcı adı yanlış veya hesap özel/kısıtlı.")
            print(Fore.YELLOW + "Doğru format: @kullaniciadi")
        else:
            print(Fore.RED + f"Hata: Videolar indirilemedi. Detay: {e.stderr or 'Bilinmeyen hata, stderr boş.'}")
            print(Fore.YELLOW + f"Kullanıcı adı yanlış, videolar özel, internet bağlantısı sorunlu olabilir veya yt-dlp güncel değil. 'yt-dlp -U' dene.")
    except FileNotFoundError:
        print(Fore.RED + "Hata: yt-dlp komutu bulunamadı. Lütfen 'pip install yt-dlp' yapın.")
    except subprocess.TimeoutExpired:
        print(Fore.RED + "Hata: İndirme zaman aşımına uğradı. İnternet bağlantınızı kontrol edin veya tekrar deneyin.")

def download_multiple_profiles():
    """Toplu TikTok kullanıcı videoları indirir (max 10)."""
    input_data = input(Fore.CYAN + "Virgülle ayrılmış TikTok kullanıcı adlarını girin (ör: user1,user2,user3 – max 10): ").strip()
    if input_data:
        usernames = [u.strip() for u in input_data.split(',') if u.strip()]
        if len(usernames) > 10:
            print(Fore.RED + "Hata: Maksimum 10 kullanıcı girebilirsiniz!")
            return
        if len(usernames) == 0:
            print(Fore.RED + "Hata: Geçerli kullanıcı adı girilmedi!")
            return
        
        # Toplu indirme için video sayısı sor
        max_videos = input(Fore.CYAN + "Her kullanıcı için kaç video indireceksin? (ör: 50, 100, 200; tümü için Enter): ").strip()
        if max_videos and not max_videos.isdigit():
            print(Fore.RED + "Hata: Geçerli bir sayı girin (ör: 50, 100) veya tümü için Enter'a basın!")
            return
        max_videos = int(max_videos) if max_videos else None

        print(Fore.YELLOW + f"{len(usenames)} kullanıcı için indirme başlıyor...")
        for i, username in enumerate(usernames, 1):
            print(Fore.CYAN + f"[{i}/{len(usernames)}] {username} işleniyor...")
            download_profile_videos(username)
            time.sleep(5)  # Rate limit için bekleme
    else:
        print(Fore.RED + "Geçersiz giriş!")

def download_from_file():
    """Metin dosyasındaki TikTok linklerinden videoları indirir."""
    print(Fore.YELLOW + "Linklerin olduğu bir metin dosyası seçin veya elle oluşturun.")
    create_file = input(Fore.CYAN + "Yeni bir metin dosyası oluşturmak ister misiniz? (e/h): ").lower()
    if create_file == 'e':
        file_path = os.path.join(OUTPUT_FOLDER, "tiktok_links.txt")
        print(Fore.CYAN + f"Örnek dosya oluşturuluyor: {file_path}")
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write("https://www.tiktok.com/@kullanici/video/123456789\n")
                f.write("# Örnek: Her satıra bir link ekleyin\n")
            print(Fore.GREEN + f"Dosya oluşturuldu: {file_path}. Lütfen linkleri ekleyip tekrar seçin.")
            print(Fore.YELLOW + "Dosyayı düzenlemek için: nano " + file_path)
            return
        except PermissionError:
            print(Fore.RED + "Hata: Dosya oluşturulamadı. Depolama izni verdiğinizden emin olun: termux-setup-storage")
            return

    file_path = select_file()
    if not file_path:
        return
    if not os.path.isfile(file_path):
        print(Fore.RED + "Hata: Dosya bulunamadı!")
        return
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            links = [line.strip() for line in file if line.strip() and not line.startswith('#')]
    except PermissionError:
        print(Fore.RED + "Hata: Dosyaya erişilemedi. Depolama izni verdiğinizden emin olun: termux-setup-storage")
        return
    if not links:
        print(Fore.RED + "Hata: Dosya boş veya geçerli link içermiyor!")
        return
    
    # Dosyadan indirme için video sayısı sor
    max_videos = input(Fore.CYAN + "Kaç video indireceksin? (ör: 50, 100, 200; tümü için Enter): ").strip()
    if max_videos and not max_videos.isdigit():
        print(Fore.RED + "Hata: Geçerli bir sayı girin (ör: 50, 100) veya tümü için Enter'a basın!")
        return
    max_videos = int(max_videos) if max_videos else None

    print(Fore.YELLOW + f"{len(links)} video indiriliyor...")
    for i, link in enumerate(links, 1):
        print(Fore.CYAN + f"[{i}/{len(links)}] {link} indiriliyor...")
        cmd = ["yt-dlp", "-o", f"{OUTPUT_FOLDER}/%(uploader)s - %(title)s.%(ext)s", "--no-download-archive", "--verbose", "--ignore-errors", "--no-warnings", link]
        if max_videos:
            cmd.extend(["--max-downloads", str(max_videos)])
        try:
            result = subprocess.run(cmd, check=True, capture_output=False, text=True, timeout=600)
            print(Fore.GREEN + f"{link} indirildi!")
        except subprocess.CalledProcessError as e:
            if e.returncode == 101:
                print(Fore.RED + f"Hata: yt-dlp çöktü (exit status 101). Video özel olabilir veya extractor hatası.")
                print(Fore.YELLOW + "Güncellemeyi dene: 'yt-dlp -U' veya internet bağlantısını kontrol et.")
            elif e.stderr and "Maximum number of downloads reached" in e.stderr:
                print(Fore.GREEN + f"{max_videos} video başarıyla indirildi, işlem tamamlandı!")
            elif e.stderr and "Unsupported URL" in e.stderr:
                print(Fore.RED + f"Hata: Geçersiz URL: {link}. Doğru formatta link girin.")
                print(Fore.YELLOW + "Örnek: https://www.tiktok.com/@kullanici/video/123456789")
            else:
                print(Fore.RED + f"Hata: {link} indirilemedi. Detay: {e.stderr or 'Bilinmeyen hata, stderr boş.'}")
        except FileNotFoundError:
            print(Fore.RED + "Hata: yt-dlp komutu bulunamadı. Lütfen 'pip install yt-dlp' yapın.")
        except subprocess.TimeoutExpired:
            print(Fore.RED + "Hata: İndirme zaman aşımına uğradı. İnternet bağlantınızı kontrol edin veya tekrar deneyin.")
        time.sleep(2)  # Rate limit için bekleme

def main_menu():
    """Ana menüyü gösterir ve kullanıcı seçimini alır."""
    if not check_yt_dlp():
        input(Fore.RED + "Devam etmek için bir tuşa basın...")
        return
    if not check_download_folder():
        input(Fore.RED + "Devam etmek için bir tuşa basın...")
        return
    while True:
        try:
            clear_screen()
            print(Fore.BLUE + Style.BRIGHT + """
            ╔════════════════════════════════════╗
            ║                                    ║
            ║      SAMIULLAH DILSUZ             ║
            ║                                    ║
            ╚════════════════════════════════════╝
            """)
            print(Fore.CYAN + "İndirme klasörü: " + Fore.GREEN + OUTPUT_FOLDER)
            print(Fore.YELLOW + "1. Tek video indir")
            print(Fore.YELLOW + "2. Bir kullanıcının videolarını indir (otomatik alt klasör ile)")
            print(Fore.YELLOW + "3. Metin dosyasındaki linklerden indir")
            print(Fore.YELLOW + "4. Toplu kullanıcı videoları indir (virgülle ayrılmış, max 10)")
            print(Fore.YELLOW + "5. Çıkış")
            choice = input(Fore.CYAN + "Seçiminizi yapın (1-5): ").strip()

            if choice == '1':
                download_single_video()
            elif choice == '2':
                username = input(Fore.CYAN + "TikTok kullanıcı adını girin (ör: @kullaniciadi veya kullaniciadi): ").strip()
                download_profile_videos(username)
            elif choice == '3':
                download_from_file()
            elif choice == '4':
                download_multiple_profiles()
            elif choice == '5':
                print(Fore.GREEN + "Programdan çıkılıyor... Görüşürüz! 😊")
                break
            else:
                print(Fore.RED + "Geçersiz seçim! Lütfen 1-5 arasında bir sayı girin.")
            input(Fore.CYAN + "\nDevam etmek için bir tuşa basın...")
        except Exception as e:
            print(Fore.RED + f"Beklenmeyen bir hata oluştu: {str(e)}")
            print(Fore.YELLOW + "Menüye geri dönülüyor...")
            input(Fore.CYAN + "\nDevam etmek için bir tuşa basın...")

if __name__ == "__main__":
    print(Fore.BLUE + "Hoş geldiniz! SAMIULLAH DILSUZ TikTok video indirme aracına başlıyoruz...")
    main_menu()