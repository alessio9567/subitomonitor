"""
Evaluator module - uses Grok API to evaluate ads
"""
import requests
import json
import logging
import re
from typing import Optional, Dict

logger = logging.getLogger(__name__)

class GrokEvaluator:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.x.ai/v1/chat/completions"
        self.model = "grok-beta"

    def evaluate_ad(self, category: str, title: str, price: float, description: str,
                   condition: str, location: str) -> Optional[Dict]:
        """
        Evaluate an ad using Grok API to determine if it's a potential deal.
        Returns dict with is_deal, estimated_value, discount_percent, evaluation_text.
        """
        try:
            prompt = self._build_prompt(category, title, price, description, condition, location)
            response = self._call_grok_api(prompt)
            
            if not response:
                return None

            # Parse response to extract evaluation
            evaluation = self._parse_evaluation_response(response, price)
            return evaluation

        except Exception as e:
            logger.error(f"Error evaluating ad: {e}")
            return None

    def _build_prompt(self, category: str, title: str, price: float, description: str,
                     condition: str, location: str) -> str:
        """Build prompt for Grok API."""
        prompt = f"""Valuta se questo annuncio su Subito.it per oggetti da collezionismo potrebbe essere un potenziale affare o discount da valutare, basandoti su prezzi di mercato attuali, rarità, condizione e valore stimato. Sii precauzionale, evidenzia rischi e non dichiarare certezze assolute. Calcola la % di sconto stimata.

Dettagli annuncio:
- Categoria: {category}
- Titolo: {title}
- Prezzo: {price}€
- Descrizione: {description}
- Condizione: {condition}
- Location: {location}

Confronta con prezzi medi online (es. eBay, siti specializzati) e indica:
1. Valore stimato di mercato (in €).
2. Se potrebbe essere un potenziale affare (sì/no/magari) e perché, includendo caveat.
3. Suggerimenti: cosa controllare prima di comprare (es. autenticità, spedizione).

IMPORTANT: Rispondi SOLO nel seguente formato esatto, con ogni risposta su una riga:
ESTIMATED_VALUE: [numero€]
IS_DEAL: [sì/no/magari]
DISCOUNT_PERCENT: [numero]
EVALUATION: [testo breve max 100 parole]

Esempio:
ESTIMATED_VALUE: 150€
IS_DEAL: magari
DISCOUNT_PERCENT: 20
EVALUATION: Potrebbe essere un affare se autentico. Verifica marca originale, stato della confezione e venditore affidabile."""

        return prompt

    def _call_grok_api(self, prompt: str) -> Optional[str]:
        """Call Grok API endpoint."""
        try:
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}"
            }

            payload = {
                "model": self.model,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": 0.7,
                "max_tokens": 300
            }

            response = requests.post(self.base_url, json=payload, headers=headers, timeout=30)
            response.raise_for_status()

            data = response.json()
            if 'choices' in data and len(data['choices']) > 0:
                return data['choices'][0]['message']['content']

            logger.warning("Unexpected Grok API response format")
            return None

        except requests.exceptions.RequestException as e:
            logger.error(f"Grok API request failed: {e}")
            return None
        except Exception as e:
            logger.error(f"Error calling Grok API: {e}")
            return None

    def _parse_evaluation_response(self, response: str, original_price: float) -> Optional[Dict]:
        """Parse Grok API response to extract evaluation data."""
        try:
            lines = response.strip().split('\n')
            evaluation = {
                'is_deal': 'no',
                'estimated_value': None,
                'discount_percent': 0,
                'evaluation_text': response
            }

            for line in lines:
                if line.startswith('ESTIMATED_VALUE:'):
                    try:
                        value_str = line.replace('ESTIMATED_VALUE:', '').strip().replace('€', '').strip()
                        evaluation['estimated_value'] = float(value_str)
                    except ValueError:
                        pass

                elif line.startswith('IS_DEAL:'):
                    deal_value = line.replace('IS_DEAL:', '').strip().lower()
                    if deal_value in ['sì', 'si', 'yes', 'magari', 'maybe', 'no', 'non']:
                        evaluation['is_deal'] = deal_value

                elif line.startswith('DISCOUNT_PERCENT:'):
                    try:
                        discount_str = line.replace('DISCOUNT_PERCENT:', '').strip().replace('%', '').strip()
                        evaluation['discount_percent'] = float(discount_str)
                    except ValueError:
                        pass

                elif line.startswith('EVALUATION:'):
                    evaluation['evaluation_text'] = line.replace('EVALUATION:', '').strip()

            # Fallback: calcola sconto se valore stimato è disponibile
            if evaluation['estimated_value'] and original_price:
                calc_discount = ((evaluation['estimated_value'] - original_price) / evaluation['estimated_value']) * 100
                if evaluation['discount_percent'] == 0:
                    evaluation['discount_percent'] = calc_discount

            return evaluation

        except Exception as e:
            logger.error(f"Error parsing evaluation response: {e}")
            logger.debug(f"Response was: {response}")
            return None

    def is_good_deal(self, is_deal: str, discount_percent: float, min_discount: float = 10) -> bool:
        """Check if ad meets deal criteria."""
        return is_deal in ['sì', 'si', 'magari', 'maybe'] and discount_percent >= min_discount
