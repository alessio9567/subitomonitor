"""
Scraping module for Subito.it with ethical guidelines
"""
import requests
from bs4 import BeautifulSoup
from urllib.robotparser import RobotFileParser
import time
import random
import logging
from typing import List, Dict, Optional
import re
from urllib.parse import quote

logger = logging.getLogger(__name__)

class SubitoScraper:
    def __init__(self, delay_min: int = 5, delay_max: int = 10):
        self.delay_min = delay_min
        self.delay_max = delay_max
        self.base_url = "https://www.subito.it"
        self.robots_parser = RobotFileParser()
        self.user_agent = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        self.session = requests.Session()
        self.session.headers.update({'User-Agent': self.user_agent})
        self.verify_scraping_allowed()

    def verify_scraping_allowed(self) -> bool:
        """Verify if scraping is allowed via robots.txt check."""
        try:
            self.robots_parser.set_url(f'{self.base_url}/robots.txt')
            self.robots_parser.read()
            
            test_url = f'{self.base_url}/annunci-italia/vendita/collezionismo/'
            if not self.robots_parser.can_fetch(self.user_agent, test_url):
                logger.warning("robots.txt indicates scraping may not be allowed for this user-agent")
                return False
            
            logger.info("Scraping authorized by robots.txt")
            return True
        except Exception as e:
            logger.warning(f"Could not verify robots.txt: {e}. Proceeding with caution.")
            return True

    def apply_ethical_delay(self) -> None:
        """Apply random delay between requests."""
        delay = random.uniform(self.delay_min, self.delay_max)
        logger.debug(f"Applying ethical delay: {delay:.2f}s")
        time.sleep(delay)

    def fetch_page(self, url: str) -> Optional[str]:
        """Fetch a page with ethical guidelines."""
        try:
            self.apply_ethical_delay()
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            logger.error(f"Error fetching {url}: {e}")
            return None

    def parse_annunci_listing(self, html: str, category: str = 'collezionismo') -> List[Dict]:
        """Parse Subito.it annunci listing page."""
        try:
            soup = BeautifulSoup(html, 'html.parser')
            ads = []

            # Cerca elementi annunci (la struttura può variare)
            # Tenta di trovare contenitori annunci comuni
            ad_items = soup.find_all('a', {'data-test-id': 'ad-link'}) or \
                       soup.find_all('div', class_=re.compile(r'listing|item|ad', re.I)) or \
                       soup.find_all('article')

            for item in ad_items[:50]:  # Limita a 50 annunci per richiesta
                try:
                    ad_data = self.extract_ad_info(item)
                    if ad_data:
                        ad_data['category'] = category
                        ads.append(ad_data)
                except Exception as e:
                    logger.debug(f"Error parsing ad item: {e}")
                    continue

            logger.info(f"Parsed {len(ads)} ads from listing")
            return ads
        except Exception as e:
            logger.error(f"Error parsing annunci listing: {e}")
            return []

    def extract_ad_info(self, element) -> Optional[Dict]:
        """Extract individual ad information from HTML element."""
        try:
            ad_info = {}

            # Estrai titolo
            title_elem = element.find('h2') or element.find('span', class_=re.compile(r'title', re.I))
            ad_info['title'] = title_elem.get_text(strip=True) if title_elem else 'N/A'

            # Estrai prezzo
            price_elem = element.find('span', class_=re.compile(r'price', re.I)) or \
                        element.find('div', class_=re.compile(r'price', re.I))
            price_text = price_elem.get_text(strip=True) if price_elem else ''
            ad_info['price'] = self.parse_price(price_text)

            # Estrai link
            link_elem = element.find('a', href=True)
            if link_elem:
                link = link_elem['href']
                ad_info['link'] = link if link.startswith('http') else f"{self.base_url}{link}"
                # Genera ID da link
                ad_info['ad_id'] = self.generate_ad_id(ad_info['link'])
            else:
                return None

            # Estrai descrizione
            desc_elem = element.find('p') or element.find('span', class_=re.compile(r'desc', re.I))
            ad_info['description'] = desc_elem.get_text(strip=True) if desc_elem else ''

            # Estrai location
            location_elem = element.find('span', class_=re.compile(r'location', re.I)) or \
                           element.find('div', class_=re.compile(r'location', re.I))
            ad_info['location'] = location_elem.get_text(strip=True) if location_elem else 'N/A'

            # Estrai condizione
            condition_elem = element.find('span', class_=re.compile(r'condition', re.I))
            ad_info['condition'] = condition_elem.get_text(strip=True) if condition_elem else 'Non specificata'

            # Placeholder per coordinate (richiederebbero geolocalizzazione)
            ad_info['location_lat'] = None
            ad_info['location_long'] = None

            return ad_info if ad_info.get('title') and ad_info.get('link') else None

        except Exception as e:
            logger.debug(f"Error extracting ad info: {e}")
            return None

    def parse_price(self, price_text: str) -> Optional[float]:
        """Extract numeric price from text."""
        try:
            # Estrai numero da testo come "250€" o "250,50 €"
            match = re.search(r'[\d.,]+', price_text.replace('.', '').replace(',', '.'))
            if match:
                return float(match.group())
            return None
        except Exception as e:
            logger.debug(f"Error parsing price '{price_text}': {e}")
            return None

    def generate_ad_id(self, link: str) -> str:
        """Generate unique ad ID from link."""
        import hashlib
        return hashlib.md5(link.encode()).hexdigest()[:12]

    def search_category(self, category_slug: str = 'collezionismo', page: int = 1) -> List[Dict]:
        """Search for ads in a specific category."""
        url = f"{self.base_url}/annunci-italia/vendita/{category_slug}/?pag={page}"
        logger.info(f"Scraping: {url}")
        
        html = self.fetch_page(url)
        if not html:
            return []
        
        return self.parse_annunci_listing(html, category_slug)

    def search_by_keywords(self, keywords: str, page: int = 1) -> List[Dict]:
        """Search for ads by keywords."""
        # Subito usa parametri GET per ricerca
        search_url = f"{self.base_url}/annunci-italia/vendita/collezionismo/?q={quote(keywords)}&pag={page}"
        logger.info(f"Searching with keywords: {keywords}")
        
        html = self.fetch_page(search_url)
        if not html:
            return []
        
        return self.parse_annunci_listing(html, 'collezionismo')

    def get_category_mappings(self) -> Dict[str, str]:
        """Return mapping from category names to URL slugs."""
        return {
            'Monete d\'argento': 'monete',
            'Carte Pokémon': 'carte-pokemon',
            'Console vintage': 'console-vintage',
            'Action figure': 'action-figure',
            'Fumetti': 'fumetti',
            'Giocattoli rari': 'giocattoli-rari',
            'Libri da collezione': 'libri-da-collezione',
            'Orologi vintage': 'orologi-vintage',
            'Vinili': 'vinili',
            'Francobolli': 'francobolli',
            'Modellini': 'modellini',
            'Fotografie d\'epoca': 'fotografie-d-epoca',
            'Militaria': 'militaria',
            'Gioielli vintage': 'gioielli-vintage'
        }
