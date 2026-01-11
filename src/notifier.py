"""
Notifier module - formats and sends notifications
"""
import logging
from typing import Dict, Optional

logger = logging.getLogger(__name__)

def escape_markdown(text: str) -> str:
    """Escape special characters for Telegram Markdown V2."""
    if not text:
        return text
    
    # Caratteri che devono essere escapati in Markdown V2
    special_chars = ['_', '*', '[', ']', '(', ')', '~', '`', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!']
    
    for char in special_chars:
        text = text.replace(char, f'\\{char}')
    
    return text

class AlertFormatter:
    @staticmethod
    def format_deal_alert(ad: Dict, evaluation: Dict) -> str:
        """Format a deal alert message for Telegram."""
        try:
            title = ad.get('title', 'N/A')
            price = ad.get('price', 'N/A')
            location = ad.get('location', 'N/A')
            description = ad.get('description', '')[:100]  # Prima 100 caratteri
            link = ad.get('link', '')
            ad_id = ad.get('ad_id', '')

            est_value = evaluation.get('estimated_value', 'N/A')
            discount = evaluation.get('discount_percent', 0)
            eval_text = evaluation.get('evaluation_text', '')
            is_deal = evaluation.get('is_deal', 'magari')

            # Emoji e titolo
            message = "🔔 <b>Potenziale discount da valutare in Collezionismo</b>!\n\n"

            # Dettagli annuncio
            message += f"<b>Titolo:</b> {title}\n"
            message += f"<b>Prezzo:</b> {price}€"
            if est_value != 'N/A':
                message += f" (Valore stimato: {est_value}€)"
            message += "\n"

            if discount > 0:
                message += f"<b>Sconto stimato:</b> {discount:.1f}%\n"

            message += f"<b>Location:</b> {location}\n"
            message += f"\n<b>Descrizione breve:</b>\n<i>{description}...</i>\n"

            message += f"\n<b>Valutazione preliminare:</b>\n<i>{eval_text}</i>\n"

            message += "\n⚠️ Questo sembra un potenziale affare, ma valutalo con attenzione – "
            message += "annunci online possono variare. Verifica autenticità e venditore.\n"

            if link:
                message += f"\n<a href=\"{link}\">Visualizza annuncio</a>\n"

            message += f"\n<i>ID Annuncio: {ad_id}</i>"

            return message

        except Exception as e:
            logger.error(f"Error formatting deal alert: {e}")
            return "⚠️ Errore nella formattazione dell'alert. Riprova più tardi."

    @staticmethod
    def format_deals_list(deals: list, limit: int = 20) -> str:
        """Format list of active deals."""
        if not deals:
            return "❌ Nessun affare trovato al momento."

        message = f"🎯 <b>Affari Attivi</b> ({len(deals[:limit])} trovati)\n\n"

        for i, deal in enumerate(deals[:limit], 1):
            title = deal.get('title', 'N/A')
            price = deal.get('price', 'N/A')
            discount = deal.get('discount_percent', 0)
            location = deal.get('location', 'N/A')

            message += f"{i}. <b>{title}</b>\n"
            message += f"   💰 {price}€ (-{discount:.1f}%)\n"
            message += f"   📍 {location}\n"
            message += f"   <code>/dettagli {deal.get('ad_id', '')}</code>\n\n"

        message += "<i>Usa /dettagli [id] per visualizzare l'annuncio completo</i>"
        return message

    @staticmethod
    def format_setup_start() -> str:
        """Format initial setup message."""
        return """<b>Benvenuto nel Bot Subito Monitor!</b> 🤖

Questo bot ti aiuta a trovare potenziali affari su Subito.it nel mondo del collezionismo.

<b>Iniziamo la configurazione:</b>

1️⃣ Scegli le categorie di interesse
2️⃣ Imposta la tua location (per filtri geografici)
3️⃣ Imposta i filtri di prezzo (opzionale)

Scrivi <code>/imposta_categorie</code> per iniziare oppure <code>/help</code> per tutti i comandi."""

    @staticmethod
    def format_help() -> str:
        """Format help message."""
        return """<b>📚 Comandi Disponibili</b>

<b>Setup e Preferenze:</b>
<code>/start</code> - Avvia il bot
<code>/imposta_categorie</code> - Scegli categorie di interesse
<code>/imposta_location</code> - Imposta la tua posizione
<code>/imposta_prezzo MAX</code> - Imposta prezzo massimo
<code>/imposta_keyword</code> - Aggiungi parole chiave
<code>/mostra_preferenze</code> - Mostra le tue preferenze

<b>Monitoraggio e Ricerca:</b>
<code>/deals_attivi</code> - Mostra affari attivi e verificati
<code>/dettagli ID</code> - Visualizza dettagli di un annuncio
<code>/ignora ID</code> - Ignora un annuncio

<b>Gestione Alert:</b>
<code>/pause</code> - Pausa temporaneamente gli alert
<code>/resume</code> - Riprendi gli alert
<code>/help</code> - Mostra questo messaggio

<b>Info:</b>
<code>/stats</code> - Visualizza statistiche

✅ Il bot controlla nuovi annunci ogni giorno alle 8:00 AM
⚠️ Le valutazioni sono indicative - verifica sempre prima di comprare!"""

    @staticmethod
    def format_preferences(prefs: Dict, categories: list) -> str:
        """Format user preferences display."""
        message = "⚙️ <b>Le Tue Preferenze</b>\n\n"

        if categories:
            cat_list = ", ".join(categories)
            message += f"<b>Categorie:</b> {cat_list}\n"
        else:
            message += "<b>Categorie:</b> Non impostate (<code>/imposta_categorie</code>)\n"

        if prefs.get('location_lat'):
            message += f"<b>Location:</b> {prefs.get('location', 'Impostata')} "
            message += f"(Raggio: {prefs.get('location_radius_km', 50)}km)\n"
        else:
            message += "<b>Location:</b> Non impostata (<code>/imposta_location</code>)\n"

        if prefs.get('max_price'):
            message += f"<b>Prezzo max:</b> {prefs.get('max_price')}€\n"
        else:
            message += "<b>Prezzo max:</b> Non impostato\n"

        if prefs.get('keywords'):
            message += f"<b>Parole chiave:</b> {prefs.get('keywords')}\n"
        else:
            message += "<b>Parole chiave:</b> Nessuna\n"

        if prefs.get('paused'):
            message += "\n🔕 <b>Alert PAUSED</b> - Usa <code>/resume</code> per riattivare"
        else:
            message += "\n✅ <b>Alert ATTIVI</b>"

        return message

    @staticmethod
    def format_ad_details(ad: Dict, evaluation: Dict) -> str:
        """Format full ad details."""
        message = f"📋 <b>Dettagli Annuncio</b>\n\n"
        message += f"<b>Titolo:</b> {ad.get('title', 'N/A')}\n"
        message += f"<b>Prezzo:</b> {ad.get('price', 'N/A')}€\n"
        message += f"<b>Location:</b> {ad.get('location', 'N/A')}\n"
        message += f"<b>Condizione:</b> {ad.get('condition', 'N/A')}\n\n"

        message += f"<b>Descrizione:</b>\n<i>{ad.get('description', 'N/A')}</i>\n\n"

        if evaluation:
            message += f"<b>Valutazione:</b>\n<i>{evaluation.get('evaluation_text', '')}</i>\n"
            message += f"<b>Valore stimato:</b> {evaluation.get('estimated_value', 'N/A')}€\n"
            message += f"<b>Sconto:</b> {evaluation.get('discount_percent', 0):.1f}%\n"

        if ad.get('link'):
            message += f"\n<a href=\"{ad.get('link')}\">Apri su Subito.it</a>"

        message += f"\n\n<i>ID: {ad.get('ad_id')}</i>"
        return message

    @staticmethod
    def format_error(error_type: str) -> str:
        """Format error message."""
        errors = {
            'invalid_location': '❌ <b>Location non valida.</b> Usa <code>/imposta_location</code> per reimpostare.',
            'invalid_price': '❌ <b>Prezzo non valido.</b> Usa <code>/imposta_prezzo 500</code> (numero positivo)',
            'no_categories': '❌ <b>Seleziona almeno una categoria</b> con <code>/imposta_categorie</code>',
            'api_error': '⚠️ <b>Errore temporaneo.</b> Riprova più tardi.',
            'no_ads': '📭 <b>Nessun annuncio trovato</b> con i tuoi filtri.',
            'not_found': '❌ <b>Annuncio non trovato.</b>'
        }
        return errors.get(error_type, '❌ <b>Errore sconosciuto.</b>')
