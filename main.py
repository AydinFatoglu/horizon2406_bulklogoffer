import requests
import urllib3
import pandas as pd
from datetime import datetime
import os

# SSL uyarılarını kapat
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Horizon Connection Server bilgileri
CONNECTION_SERVER = "server_fqdn"
DOMAIN = "domain"
USERNAME = "adminuser"
PASSWORD = "**********"

# Excel dosyası
EXCEL_FILE = r"C:\Users\user\Downloads\ExcelReport.xlsx"

class HorizonSessionManager:
    def __init__(self, server, domain, username, password):
        self.server = server
        self.base_url = f"https://{server}/rest"
        self.token = None
        self.domain = domain
        self.username = username
        self.password = password
        self.machines = {}
    
    def login(self):
        """Horizon'a login ol"""
        url = f"{self.base_url}/login"
        payload = {
            "domain": self.domain,
            "username": self.username,
            "password": self.password
        }
        
        response = requests.post(url, json=payload, verify=False)
        
        if response.status_code == 200:
            self.token = response.json()['access_token']
            print(f"[{datetime.now().strftime('%H:%M:%S')}] Login başarılı")
            return True
        else:
            print(f"[{datetime.now().strftime('%H:%M:%S')}] Login hatası: {response.status_code}")
            return False
    
    def get_all_machines(self):
        """Tüm VM'leri çek"""
        print(f"[{datetime.now().strftime('%H:%M:%S')}] VM bilgileri alınıyor...")
        
        url = f"{self.base_url}/inventory/v1/machines"
        headers = {"Authorization": f"Bearer {self.token}"}
        
        response = requests.get(url, headers=headers, verify=False)
        
        if response.status_code == 200:
            machines = response.json()
            
            for machine in machines:
                machine_id = machine.get('id')
                dns_name = machine.get('dns_name', '').lower()
                name = machine.get('name', '').lower()
                
                self.machines[machine_id] = {
                    'dns_name': dns_name,
                    'name': name,
                    'short_name': dns_name.split('.')[0] if dns_name else name
                }
            
            print(f"[{datetime.now().strftime('%H:%M:%S')}] {len(self.machines)} VM bilgisi alındı")
            return True
        else:
            print(f"[{datetime.now().strftime('%H:%M:%S')}] VM listesi alınamadı: {response.status_code}")
            return False
    
    def get_sessions(self):
        """Tüm session'ları al"""
        url = f"{self.base_url}/inventory/v2/sessions"
        headers = {"Authorization": f"Bearer {self.token}"}
        
        response = requests.get(url, headers=headers, verify=False)
        
        if response.status_code == 200:
            sessions = response.json()
            print(f"[{datetime.now().strftime('%H:%M:%S')}] {len(sessions)} session alındı")
            return sessions
        else:
            print(f"[{datetime.now().strftime('%H:%M:%S')}] Session listesi alınamadı: {response.status_code}")
            return []
    
    def logoff_session(self, session_id, username, machine_name):
        """Session logoff - Çalışan format"""
        url = f"{self.base_url}/inventory/v1/sessions/action/logoff"
        headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }
        
        # Çalışan format: Direkt array [session_id]
        payload = [session_id]
        
        response = requests.post(url, headers=headers, json=payload, verify=False)
        
        if response.status_code in [200, 204]:
            print(f"[{datetime.now().strftime('%H:%M:%S')}] ✓ Logoff başarılı: {username} ({machine_name})")
            return True
        else:
            print(f"[{datetime.now().strftime('%H:%M:%S')}] ✗ Logoff hatası: {username}")
            print(f"    Status: {response.status_code}")
            print(f"    Response: {response.text}")
            return False
    
    def read_disconnected_users_from_excel(self, filename):
        """Excel'den DISCONNECTED kullanıcıları oku"""
        if not os.path.exists(filename):
            print(f"[{datetime.now().strftime('%H:%M:%S')}] HATA: Dosya bulunamadı!")
            return []
        
        try:
            print(f"[{datetime.now().strftime('%H:%M:%S')}] Excel dosyası okunuyor...")
            df = pd.read_excel(filename, engine='openpyxl')
            
            if 'User' not in df.columns or 'Session State' not in df.columns:
                print(f"[{datetime.now().strftime('%H:%M:%S')}] HATA: Gerekli sütunlar bulunamadı!")
                return []
            
            disconnected_df = df[df['Session State'].str.strip().str.lower() == 'disconnected']
            
            users_info = []
            for _, row in disconnected_df.iterrows():
                user_full = str(row['User']).strip()
                dns_name = str(row['DNS Name']).strip() if 'DNS Name' in row else 'Unknown'
                username = user_full.split('\\')[-1].lower()
                vm_short_name = dns_name.split('.')[0].lower() if dns_name != 'Unknown' else ''
                
                users_info.append({
                    'full_username': user_full,
                    'username': username,
                    'dns_name': dns_name,
                    'vm_short_name': vm_short_name
                })
            
            print(f"[{datetime.now().strftime('%H:%M:%S')}] {len(users_info)} DISCONNECTED kullanıcı okundu")
            return users_info
            
        except Exception as e:
            print(f"[{datetime.now().strftime('%H:%M:%S')}] Excel okuma hatası: {str(e)}")
            return []
    
    def logoff_users_from_excel(self, excel_file):
        """Excel'deki DISCONNECTED kullanıcıları logoff et"""
        print(f"\n{'='*80}")
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Excel'den DISCONNECTED Kullanıcı Logoff İşlemi")
        print(f"{'='*80}\n")
        
        target_users = self.read_disconnected_users_from_excel(excel_file)
        
        if not target_users:
            print("DISCONNECTED kullanıcı bulunamadı")
            return
        
        print(f"\n{'='*80}")
        print(f"Excel'den Okunan DISCONNECTED Kullanıcılar ({len(target_users)} adet):")
        print(f"{'='*80}")
        for idx, user_info in enumerate(target_users, 1):
            print(f"{idx:3}. {user_info['username']:20} | VM: {user_info['vm_short_name']}")
        print(f"{'='*80}\n")
        
        # PAUSE - Onay al
        print(f"UYARI: {len(target_users)} kullanıcı LOGOFF edilecek!")
        confirmation = input("\nDevam etmek istiyor musunuz? (EVET/hayir): ").strip().upper()
        if confirmation != 'EVET':
            print(f"\n[{datetime.now().strftime('%H:%M:%S')}] İşlem iptal edildi")
            return
        
        print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Veriler hazırlanıyor...\n")
        
        # VM bilgilerini al
        if not self.get_all_machines():
            print("VM bilgileri alınamadı, işlem sonlandırılıyor")
            return
        
        # Session bilgilerini al
        sessions = self.get_sessions()
        
        if not sessions:
            print("Session listesi alınamadı, işlem sonlandırılıyor")
            return
        
        print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Logoff işlemi başlıyor...\n")
        
        logoff_success = 0
        logoff_failed = 0
        not_found = []
        
        # Her kullanıcı için session bul ve logoff et
        for user_info in target_users:
            username = user_info['username']
            full_username = user_info['full_username']
            target_vm = user_info['vm_short_name']
            
            session_found = False
            
            print(f"[{datetime.now().strftime('%H:%M:%S')}] İşleniyor: {full_username} (VM: {target_vm})")
            
            # Session'larda ara
            for session in sessions:
                session_id = session.get('id')
                session_state = session.get('session_state', '')
                machine_id = session.get('machine_id')
                
                if not machine_id:
                    continue
                
                machine_info = self.machines.get(machine_id)
                
                if not machine_info:
                    continue
                
                machine_short = machine_info.get('short_name', '')
                
                # VM adı eşleşiyor mu?
                if target_vm == machine_short:
                    session_found = True
                    
                    if session_state == 'DISCONNECTED':
                        if self.logoff_session(session_id, full_username, machine_short):
                            logoff_success += 1
                        else:
                            logoff_failed += 1
                    else:
                        print(f"    → Durum {session_state}, atlanıyor")
                    
                    break
            
            if not session_found:
                print(f"    ✗ Session bulunamadı")
                not_found.append(user_info)
        
        # Özet rapor
        print(f"\n{'='*80}")
        print(f"[{datetime.now().strftime('%H:%M:%S')}] İşlem Tamamlandı!")
        print(f"{'='*80}")
        print(f"Excel'den okunan DISCONNECTED kullanıcı: {len(target_users)}")
        print(f"Başarılı logoff: {logoff_success}")
        print(f"Başarısız logoff: {logoff_failed}")
        print(f"Session bulunamayan: {len(not_found)}")
        
        if not_found:
            print(f"\nSession Bulunamayan Kullanıcılar:")
            for user_info in not_found:
                print(f"  - {user_info['full_username']} ({user_info['vm_short_name']})")
        
        print(f"{'='*80}\n")
    
    def logout(self):
        """Logout"""
        url = f"{self.base_url}/logout"
        headers = {"Authorization": f"Bearer {self.token}"}
        requests.post(url, headers=headers, verify=False)
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Logout yapıldı")


def main():
    manager = HorizonSessionManager(
        server=CONNECTION_SERVER,
        domain=DOMAIN,
        username=USERNAME,
        password=PASSWORD
    )
    
    if manager.login():
        manager.logoff_users_from_excel(EXCEL_FILE)
        manager.logout()
    else:
        print("Login başarısız, işlem sonlandırılıyor")


if __name__ == "__main__":
    main()
