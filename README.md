# VMware Horizon Disconnected Session Logoff Tool

Automatically logoff disconnected VDI sessions in VMware Horizon using REST API. Reads user list from Excel and performs batch logoff operations.

## Features

- ✅ Read disconnected users from Excel report
- ✅ Automatic VM and session matching
- ✅ Batch logoff operations
- ✅ Safety confirmation before execution
- ✅ Detailed logging and reporting
- ✅ Error handling and retry logic

## Requirements

- Python 3.7+
- VMware Horizon 2406+ (REST API support)
- Admin credentials for Horizon Connection Server

## Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/horizon-logoff-tool.git
cd horizon-logoff-tool
```

2. Install required packages:
```bash
pip install requests urllib3 pandas openpyxl
```

## Configuration

Edit the script and update these variables:

```python
CONNECTION_SERVER = "your-horizon-server.domain.com"
DOMAIN = "your_domain"
USERNAME = "admin_user"
PASSWORD = "your_password"
EXCEL_FILE = r"C:\path\to\ExcelReport.xlsx"
```

## Excel File Format

The Excel file must contain these columns:
- **User**: Full username (e.g., `domain\username`)
- **Session State**: Session state (`Connected`, `Disconnected`)
- **DNS Name**: VM DNS name (e.g., `vm001.domain.com`)

Example:

| User | Type | DNS Name | Session State |
|------|------|----------|---------------|
| domain\user1 | Desktop | vm001.domain.com | Disconnected |
| domain\user2 | Desktop | vm002.domain.com | Disconnected |

## Usage

Run the script:

```bash
python horizon_logoff_disconnected_users.py
```

### Workflow:

1. Script reads Excel file and filters DISCONNECTED sessions
2. Displays list of users to be logged off
3. Asks for confirmation (type `EVET` to continue)
4. Fetches VM and session data from Horizon API
5. Matches users with their sessions
6. Performs logoff operations
7. Displays summary report

### Example Output:

```
================================================================================
Excel'den Okunan DISCONNECTED Kullanıcılar (15 adet):
================================================================================
  1. user1                 | VM: vm001
  2. user2                 | VM: vm002
  ...
================================================================================

UYARI: 15 kullanıcı LOGOFF edilecek!

Devam etmek istiyor musunuz? (EVET/hayir): EVET

[11:30:15] Login başarılı
[11:30:16] VM bilgileri alınıyor...
[11:30:17] 580 VM bilgisi alındı
[11:30:18] 420 session alındı
[11:30:19] Logoff işlemi başlıyor...

[11:30:20] İşleniyor: domain\user1 (VM: vm001)
[11:30:20] ✓ Logoff başarılı: domain\user1 (vm001)

================================================================================
[11:30:45] İşlem Tamamlandı!
================================================================================
Excel'den okunan DISCONNECTED kullanıcı: 15
Başarılı logoff: 14
Başarısız logoff: 0
Session bulunamayan: 1
================================================================================
```

## API Endpoints Used

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/rest/login` | POST | Authenticate and get Bearer token |
| `/rest/inventory/v1/machines` | GET | Fetch all VMs (for VM-Session matching) |
| `/rest/inventory/v2/sessions` | GET | Fetch all active sessions |
| `/rest/inventory/v1/sessions/action/logoff` | POST | Logoff specified sessions |
| `/rest/logout` | POST | Invalidate Bearer token |

## How It Works

```
1. Login to Horizon API
   ↓
2. Fetch all VMs and cache (machine_id → VM name)
   ↓
3. Fetch all active sessions
   ↓
4. Read Excel and filter DISCONNECTED users
   ↓
5. For each user:
   - Match Excel VM name with session machine_id
   - Get session_id
   - Send logoff request: POST /sessions/action/logoff
   ↓
6. Display summary report
   ↓
7. Logout from API
```

## Important Notes

⚠️ **Safety Features:**
- Requires explicit confirmation (`EVET`) before logoff
- Only logs off DISCONNECTED sessions
- Skips CONNECTED sessions automatically
- Detailed logging for audit trail

⚠️ **Limitations:**
- Only works with DISCONNECTED sessions
- Requires exact VM name match from Excel
- Network access to Horizon Connection Server required

## Troubleshooting

**"Login hatası: 401"**
- Check username, password, and domain

**"VM listesi alınamadı"**
- Verify user has admin privileges
- Check network connectivity

**"Session bulunamadı"**
- VM name in Excel might be outdated
- Session might have already ended
- Check Excel DNS Name column format

**"Logoff hatası: 400"**
- Session ID format issue (should not happen with current code)
- Check Horizon API version compatibility

## Security

- Credentials are stored in plaintext in the script
- **DO NOT commit credentials to version control**
- Consider using environment variables or secure credential storage
- Use service accounts with minimum required privileges

## License

MIT License

## Author

Aydin Fatoglu

## Contributing

Pull requests are welcome. For major changes, please open an issue first to discuss what you would like to change.

## Support

For issues and questions, please open a GitHub issue.

---

**Disclaimer:** This tool performs administrative operations on VMware Horizon environment. Use at your own risk. Always test in a non-production environment first.
