# Subito.it Collector Deal Monitor Bot 🤖

Bot Telegram per il monitoraggio automatico di affari e annunci sottocosto su **Subito.it** nel mondo del collezionismo. Utilizza scraping etico, valutazione AI via **Grok API**, e notifiche personalizzate su Telegram.

## 📋 Caratteristiche Principali

✅ **Scraping Etico**: Verifica `robots.txt`, delay random tra richieste, user-agent realistici  
✅ **Valutazione AI**: Integrazione Grok API (xAI) per stimare il valore di mercato  
✅ **Alert Personalizzati**: Filtra per categorie, location, prezzo max, parole chiave  
✅ **Database SQLite**: Archiviazione efficiente su Raspberry Pi (1GB RAM)  
✅ **Scheduling Automatico**: Monitoraggio giornaliero alle 8:00 AM  
✅ **Comandi Telegram**: Setup interattivo, query deal attivi, gestione preferenze  
✅ **Privacy**: Consenso GDPR, rispetto dati utenti  

---

## 🚀 Quick Start

### Prerequisiti
- Python 3.12+
- Token Telegram Bot (da [@BotFather](https://t.me/BotFather))
- API Key xAI Grok (da [https://console.x.ai](https://console.x.ai))
- Raspberry Pi con Raspberry Pi OS Lite (opzionale)

### Setup Locale (Development)

```bash
# Clona repository
git clone <repo_url>
cd subitomonitor

# Setup
bash setup_dev.sh

# Configura credenziali
nano .env

# Avvia bot
python -m src.bot
```

### Setup Raspberry Pi

```bash
# Su Raspberry Pi OS Lite
git clone <repo_url>
cd subitomonitor

# Installa tutto automaticamente
bash install_rpi.sh

# Modifica credenziali
nano .env

# Avvia servizio
sudo systemctl start affari_bot
sudo systemctl status affari_bot
```

---

## 📱 Comandi Bot

### Setup e Preferenze
| Comando | Descrizione |
|---------|-------------|
| `/start` | Avvia bot e mostra setup |
| `/imposta_categorie` | Scegli categorie di interesse |
| `/imposta_location` | Imposta posizione/città |
| `/imposta_prezzo 500` | Imposta prezzo massimo (€) |
| `/imposta_keyword` | Aggiungi parole chiave di ricerca |
| `/mostra_preferenze` | Visualizza tue preferenze |

### Ricerca e Affari
| Comando | Descrizione |
|---------|-------------|
| `/deals_attivi` | Mostra affari verificati e live |
| `/dettagli [id]` | Visualizza dettagli completi annuncio |
| `/ignora [id]` | Ignora un annuncio |

### Gestione Alert
| Comando | Descrizione |
|---------|-------------|
| `/pause` | Pausa alert temporaneamente |
| `/resume` | Riprendi alert |
| `/stats` | Visualizza statistiche |
| `/help` | Mostra help completo |

---

## 🗂️ Struttura Progetto

```
subitomonitor/
├── src/
│   ├── bot.py              # Main bot con comandi e handlers
│   ├── db.py               # Database manager (SQLite)
│   ├── scraper.py          # Scraping etico da Subito.it
│   ├── evaluator.py        # Integrazione Grok API
│   ├── notifier.py         # Formattazione messaggi
│   └── init_db.py          # Inizializzazione schema DB
├── systemd/
│   └── affari_bot.service  # Service systemd (Raspberry Pi)
├── requirements.txt        # Dipendenze Python
├── .env.template          # Template variabili ambiente
├── install_rpi.sh         # Script installazione Raspberry Pi
└── README.md              # Questo file
```

---

## 🔧 Configurazione

### .env

```bash
# Token Telegram (da @BotFather)
TELEGRAM_BOT_TOKEN=123456789:ABCDefGhIjKlMnOpQrStUvWxYz_1234567890

# Chiave API xAI Grok
XAI_API_KEY=xai-...

# Database
DB_PATH=affari_bot.db

# Scraping
SCRAPING_HOUR=8          # Ora monitoraggio (24-hour format)
SCRAPING_MINUTE=0        # Minuto
SCRAPING_DELAY_MIN=5     # Delay minimo tra richieste (sec)
SCRAPING_DELAY_MAX=10    # Delay massimo

# Filtri default
DEFAULT_RADIUS_KM=50     # Raggio ricerca location
MIN_DISCOUNT_PERCENT=10  # % sconto minima per alert
```

---

## 🗄️ Schema Database

### Tabelle principali
- **users**: Profili utenti Telegram
- **categories**: Categorie collezionismo (14 predefinite)
- **users_categories**: Preferenze utente (many-to-many)
- **ads**: Annunci scrapati
- **evaluations**: Valutazioni AI Grok
- **alert_log**: Log notifiche inviate
- **ignored_ads**: Annunci ignorati da utente

Vedi [src/init_db.py](src/init_db.py) per schema completo.

---

## 🌐 Scraping Etico

1. **robots.txt Check**: Verifica prima di scrapare
2. **Delay Random**: 5-10 secondi tra richieste
3. **User-Agent Realistico**: Simula browser reale
4. **Caching**: Evita rescraping inutile
5. **Rate Limiting**: Max 50 annunci per sessione

```python
# Esempio
parser = RobotFileParser()
parser.set_url('https://www.subito.it/robots.txt')
parser.read()
if parser.can_fetch(user_agent, url):
    # Scraping autorizzato
```

---

## 🤖 Valutazione Affari con Grok

**Prompt**: Valuta se annuncio è potenziale affare confrontando:
- Prezzo listato vs valore di mercato stimato
- Rarità e condizione
- Trend prezzi eBay/siti specializzati

**Output**:
```
ESTIMATED_VALUE: 150€
IS_DEAL: magari
DISCOUNT_PERCENT: 20
EVALUATION: Potrebbe essere affare se autentico...
```

**Threshold Alert**: Invia notifica solo se `is_deal` ∈ ['sì', 'magari'] E `discount_percent` > 10%

---

## 📊 Esempio Alert

```
🔔 *Potenziale discount da valutare in Collezionismo*!

**Titolo:** Console Sega Dreamcast 1999 - Perfetta
**Prezzo:** 80€ (Valore stimato: 120€)
**Sconto stimato:** 33.3%
**Location:** Milano
**Descrizione breve:** In scatola originale, completa di accessori...

*Valutazione preliminare:* Potrebbe essere buon affare se console funziona perfettamente. 
Verificare: funzionamento, cavi originali, stato lente...

Questo sembra un potenziale affare, ma valutalo con attenzione – 
annunci online possono variare.

[Link all'annuncio: subito.it/...]

_ID Annuncio: abc123def456_
```

---

## 🔒 Privacy & Sicurezza

✅ **GDPR Compliant**:
- Consenso esplicito per location
- No tracking/profiling oltre necessario
- Dati locali su Raspberry Pi (non cloud)

✅ **API Sicure**:
- HTTPS per tutte le API
- API Key non loggata
- Token Telegram in .env (non in codice)

✅ **Scraping Rispettoso**:
- Segui TOS Subito.it
- Scraping solo dati pubblici
- No rivendita dati

---

## 📊 Monitoraggio Performance (Raspberry Pi)

**Target**: <100MB RAM, CPU load minimo

```bash
# Monitor in tempo reale
watch free -h
htop

# Logs
tail -f /var/log/subitomonitor.log

# Status servizio
sudo systemctl status affari_bot
```

**Ottimizzazioni**:
- Async I/O (aiogram + APScheduler)
- SQLite (no server esterno)
- Caching annunci (no rescraping)
- Batch alert processing
- Memory limits via systemd

---

## 🐛 Troubleshooting

### Bot non si avvia
```bash
# Verifica credenziali .env
nano .env

# Testa token Telegram
curl https://api.telegram.org/bot<TOKEN>/getMe

# Visualizza errori
python -m src.bot
```

### No alert ricevuti
1. Verifica `/mostra_preferenze` - categorie impostate?
2. Controlla `/deals_attivi` - esistono affari?
3. Vedi log: `tail -f /var/log/subitomonitor.log`

### Errori Grok API
- Verificare API key valida
- Rate limit: cache risposte in DB
- Fallback: valuta manualmente senza AI

### Alto utilizzo RAM
- Riduci batch size (cfg: MAX_ADS_PER_BATCH)
- Aumenta delay tra richieste
- Pulisci DB: `DELETE FROM ads WHERE scraped_at < date('now', '-30 days')`

---

## 📚 Categorie Disponibili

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

## 🔮 Roadmap Futuri

- [ ] Multi-language support
- [ ] Web dashboard
- [ ] Webhook Telegram (vs polling)
- [ ] Cache Redis (per multi-instance)
- [ ] Notifiche via Email/WhatsApp
- [ ] Bidding alerts
- [ ] Seller reputation checks
- [ ] Machine learning per filtri

---

## 📄 Licenza

MIT License - vedi LICENSE

---

## 🤝 Contribuzioni

Segnala bug e suggerimenti via issue. PRs benvenuti!

---

## ⚠️ Disclaimer

- **Uso legale**: Scraping solo per uso personale, non commerciale
- **TOS Subito.it**: Rispettare policy e evitare overload
- **Valutazioni**: Indicative, sempre verificare prima di comprare
- **Autori**: Non responsabili per transazioni/frodi

---

## 📧 Support

Domande? Crea un issue nel repository.

---

**Made with ❤️ for collectors** 🎮📚💎

**Last Updated**: January 2026
