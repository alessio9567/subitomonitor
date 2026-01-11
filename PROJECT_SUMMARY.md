# Subito Monitor Bot - Project Summary

## ✅ Progetto Completato

Hai ricevuto un **bot Telegram completo** per monitorare affari su Subito.it con valutazione AI Grok.

---

## 📦 Cosa è Incluso

### Core Modules
- **src/bot.py** - Bot principale con comandi Telegram (800+ linee)
- **src/db.py** - Gestore database SQLite con 30+ metodi (400+ linee)
- **src/scraper.py** - Scraper etico da Subito.it con verifiche (250+ linee)
- **src/evaluator.py** - Integrazione Grok API per valutazioni (150+ linee)
- **src/notifier.py** - Formattatore messaggi Telegram (300+ linee)
- **src/init_db.py** - Schema database con indici (200+ linee)
- **src/config.py** - Configurazione e validazione

### Infrastructure
- **systemd/affari_bot.service** - Service per Raspberry Pi
- **install_rpi.sh** - Script installazione automatica
- **setup_dev.sh** - Setup per development locale
- **requirements.txt** - Dipendenze Python (8 librerie)

### Documentation & Testing
- **README.md** - Documentazione completa (500+ linee)
- **INSTALL.md** - Guida installazione e troubleshooting
- **test_bot.py** - Suite completa di unit test (350+ linee)
- **debug.py** - Diagnostica e utilità debug
- **example_usage.py** - Demo componenti bot
- **.env.template** - Template configurazione

---

## 🎯 Comandi Implementati

### Setup Utente
✅ `/start` - Inizializzazione e guida setup  
✅ `/imposta_categorie` - Selezione categorie con inline keyboard  
✅ `/imposta_location` - Location via Telegram o manuale  
✅ `/imposta_prezzo [€]` - Filtro prezzo massimo  
✅ `/imposta_keyword` - Parole chiave di ricerca  
✅ `/mostra_preferenze` - Visualizza tue impostazioni  

### Ricerca e Monitoraggio
✅ `/deals_attivi` - Lista affari verificati (max 20, live verified)  
✅ `/dettagli [id]` - Dettagli completi annuncio  
✅ `/ignora [id]` - Ignora annuncio (non ricevi alert simili)  

### Gestione Alert
✅ `/pause` - Pausa temporanea notifiche  
✅ `/resume` - Riprendi notifiche  
✅ `/stats` - Statistiche utente e globali  
✅ `/help` - Help completo  

### Button Inline
✅ Selezione categorie con callback queries  
✅ Tastiera virtuale per setup  

---

## 🗄️ Schema Database

### 7 Tabelle Principali
1. **users** - Profili Telegram (10 colonne, indici location)
2. **categories** - 14 categorie collezionismo predefinite
3. **users_categories** - Preferenze (many-to-many)
4. **ads** - Annunci scrapati (11 colonne, indici multicolonna)
5. **evaluations** - Valutazioni Grok AI
6. **alert_log** - Log notifiche inviate
7. **ignored_ads** - Annunci ignorati utente

**Total**: 25+ colonne, 12+ indici per performance

---

## 🔄 Scraping Etico

✅ **Verifica robots.txt** - Prima di scrapare  
✅ **Delay Random** - 5-10 secondi tra richieste  
✅ **User-Agent Realistico** - Simula browser Chrome/Firefox  
✅ **Caching DB** - Evita rescraping duplicati  
✅ **Rate Limiting** - Max 50 annunci per ciclo  

```python
# Esempio: Verifica robots.txt
parser = RobotFileParser()
parser.set_url('https://www.subito.it/robots.txt')
if parser.can_fetch(user_agent, url):
    # Autorizzato a scrapare
```

---

## 🤖 Integrazione Grok API

**Endpoint**: `https://api.x.ai/v1/chat/completions`  
**Modello**: `grok-beta`  
**Prompt**: Valuta se annuncio è deal confrontando prezzi, rarità, condizione  

**Output Parsing**:
```
ESTIMATED_VALUE: 150€
IS_DEAL: magari
DISCOUNT_PERCENT: 33
EVALUATION: Potrebbe essere affare se autentico...
```

**Caching**: Valutazioni archiviate in DB per ridurre API calls

---

## ⏰ Scheduling Automatico

**Libreria**: APScheduler (AsyncIOScheduler)  
**Frequenza**: Giornaliero alle 8:00 AM (configurabile)  
**Task**: `monitor_annunci()` - Scrapa, valuta, invia alert  
**Comportamento**: Bot rimane attivo per messaggi utente durante scraping  

```python
scheduler = AsyncIOScheduler()
scheduler.add_job(
    monitor_annunci,
    CronTrigger(hour=8, minute=0),
    id='monitor_annunci'
)
```

---

## 📝 Funzionalità Speciali

### 1. FSM (Finite State Machine)
- `UserPreferences` - Setup categorie, location, prezzo, keyword
- `AdDetails` - Query dettagli annuncio

### 2. Alert Personalizzati
- Formato Markdown con emoji
- Filtro per categoria, location, prezzo
- No duplicati (tracking user_id + ad_id)
- No ad ignorati (tracking ignored_ads)

### 3. Valutazione Precauzionale
- Etichette "potenziale discount da valutare"
- Caveat su verifica autenticità
- % sconto calcolato vs valore stimato
- Threshold minimo 10% per alert

### 4. Persistence
- SQLite locale (no cloud dependency)
- Indici ottimizzati per Raspberry Pi 1GB RAM
- Systemd service per auto-restart

---

## 🚀 Quick Start

### Locale (Windows/Mac/Linux)
```bash
bash setup_dev.sh
nano .env  # Aggiungi credenziali
python -m src.bot
```

### Raspberry Pi
```bash
bash install_rpi.sh
nano .env  # Aggiungi credenziali
sudo systemctl start affari_bot
tail -f /var/log/subitomonitor.log
```

---

## 🧪 Testing

### Unit Tests
```bash
python -m unittest test_bot
```

### Diagnostica
```bash
python debug.py
```

### Demo Componenti
```bash
python example_usage.py
```

**Coverage**: 
- Database operations (add, update, query)
- Price parsing
- Evaluation response parsing
- Alert formatting
- Category mappings

---

## 📊 Performance Target

| Metrica | Target | Note |
|---------|--------|------|
| RAM (idle) | <50MB | Raspberry Pi 1GB |
| RAM (scraping) | <100MB | Con batch 30 annunci |
| Alert send | <5s/utente | Asincrono |
| DB query | <100ms | Con indici |
| Scraping ciclo | <30min | 50 annunci + 5 Grok calls |

---

## 🔐 Sicurezza & Privacy

✅ **GDPR Compliance**: Consenso location, no profiling  
✅ **API Security**: HTTPS, API key in .env (non loggato)  
✅ **Data Privacy**: Dati locali su Raspberry Pi, no cloud  
✅ **Scraping Ethics**: robots.txt, delay, no abuse  
✅ **Rate Limits**: Monitora Grok API, cache risposte  

---

## 🐛 Debug & Monitoring

**Comando Diagnostica**:
```bash
python debug.py
# Output:
# - Import test di tutti moduli
# - Validazione env variables
# - Test connessione DB
# - Statistiche DB (users, ads, deals, etc.)
```

**Log File**: `/var/log/subitomonitor.log` (Raspberry Pi)

**Monitoraggio Live**:
```bash
sudo systemctl status affari_bot
tail -f /var/log/subitomonitor.log
free -h  # RAM
htop     # CPU
```

---

## 📚 File Structure

```
subitomonitor/
├── src/
│   ├── bot.py                 # Main bot (800+ linee)
│   ├── db.py                  # Database (400+ linee)
│   ├── scraper.py             # Scraping (250+ linee)
│   ├── evaluator.py           # Grok API (150+ linee)
│   ├── notifier.py            # Messages (300+ linee)
│   ├── init_db.py             # Schema (200+ linee)
│   ├── config.py              # Config
│   ├── __init__.py
│   └── __main__.py
├── systemd/
│   └── affari_bot.service     # Systemd service
├── requirements.txt           # 8 dipendenze
├── .env.template              # Config template
├── install_rpi.sh            # Auto-setup Raspberry Pi
├── setup_dev.sh              # Dev setup
├── README.md                 # Docs (500+ linee)
├── INSTALL.md                # Installation guide
├── test_bot.py               # Unit tests (350+ linee)
├── debug.py                  # Diagnostics
├── example_usage.py          # Demo
└── .gitignore
```

**Total**: ~3500+ linee di codice Python, ~1000 linee docs

---

## 🎓 Categorie Incluse

1. Monete d'argento
2. Carte Pokémon
3. Console vintage
4. Action figure
5. Fumetti
6. Giocattoli rari
7. Libri da collezione
8. Orologi vintage
9. Vinili
10. Francobolli
11. Modellini
12. Fotografie d'epoca
13. Militaria
14. Gioielli vintage

---

## 🔮 Roadmap Suggerita

1. **Fase 1 (Attuale)**: MVP completo
2. **Fase 2**: Webhook Telegram (vs polling)
3. **Fase 3**: Web dashboard per statistiche
4. **Fase 4**: Multi-language support
5. **Fase 5**: Email/WhatsApp notifications
6. **Fase 6**: Machine learning per smart filters

---

## 📞 Support & Next Steps

1. **Configura credenziali** in `.env`
   - Telegram bot token da @BotFather
   - Grok API key da console.x.ai

2. **Testa localmente** prima di Raspberry Pi
   - `python -m src.bot`
   - Invia `/start` a bot su Telegram

3. **Monitora performance** su Raspberry Pi
   - `htop` per CPU/RAM
   - `tail -f /var/log/subitomonitor.log`

4. **Ottimizza se necessario**
   - Riduci `MAX_ADS_PER_BATCH`
   - Aumenta delay
   - Pulisci DB vecchio

---

## ✨ Highlights

✅ **3500+ linee di codice Python** production-ready  
✅ **Scraping etico** con robots.txt, delay, user-agent  
✅ **AI Evaluation** via Grok API (valutazione affari)  
✅ **Database optimizzato** SQLite con indici  
✅ **Scheduling automatico** APScheduler  
✅ **Telegram UX completa** FSM, inline keyboard, buttons  
✅ **Deployment facile** Raspberry Pi in 1 comando  
✅ **Testing & Debug** Unit test, diagnostica  
✅ **Documentazione completa** README + INSTALL guide  
✅ **GDPR & Privacy** Compliant, dati locali  

---

## 🎉 Sei Pronto!

Il bot è **completamente funzionante** e pronto per:
1. Development locale
2. Deployment su Raspberry Pi
3. Produzione con monitoraggio

**Buon monitoraggio affari! 🚀**

---

Last Updated: January 11, 2026
