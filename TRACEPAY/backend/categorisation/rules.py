"""Ordered deterministic rules. Category names are identifiers resolved in Supabase."""

from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Callable

from categorisation.normalize import normalize_description, normalize_for_matching


@dataclass(frozen=True)
class Rule:
    name: str
    category_name: str
    confidence: float
    matcher: Callable[[str, str], bool]
    transaction_class: str = "spending"


def contains(*phrases: str) -> Callable[[str, str], bool]:
    patterns = tuple(_bounded_phrase(phrase) for phrase in phrases)
    return lambda description, _transaction_type: any(
        pattern.search(description) for pattern in patterns
    )


def _bounded_phrase(phrase: str) -> re.Pattern[str]:
    return re.compile(rf"(?<![A-Z0-9]){re.escape(phrase)}(?![A-Z0-9])")


MerchantGroups = tuple[tuple[str, tuple[str, ...]], ...]

# Insurers and funeral/life cover providers commonly collected by debit order.
# Bank-owned products are matched by the generic words in INSURANCE_PHRASES.
INSURER_GROUPS: MerchantGroups = (
    ("Outsurance", ("OUTSURANCE",)),
    ("Dotsure", ("DOTSURE",)),
    ("Pineapple", ("PINEAPPLE",)),
    ("Santam", ("SANTAM",)),
    ("Sanlam", ("SANLAM",)),
    ("Old Mutual", ("OLD MUTUAL", "OLDMUTUAL")),
    ("Discovery Insure", ("DISCOVERY INSURE", "DISCOVERY INSURANCE", "DISCOVERY LIFE")),
    ("Momentum", ("MOMENTUM LIFE", "MOMENTUM INSURANCE", "MOMENTUM")),
    ("Liberty", ("LIBERTY LIFE", "LIBERTY GROUP", "LIBERTY INSURANCE")),
    ("Hollard", ("HOLLARD",)),
    ("Assupol", ("ASSUPOL",)),
    ("Clientele", ("CLIENTELE",)),
    ("Avbob", ("AVBOB",)),
    ("Brightrock", ("BRIGHTROCK",)),
    ("King Price", ("KING PRICE", "KINGPRICE")),
    ("Miway", ("MIWAY",)),
    ("First for Women", ("FIRST FOR WOMEN",)),
    ("1st for You", ("1ST FOR YOU",)),
    ("Auto & General", ("AUTO & GENERAL", "AUTO AND GENERAL")),
    ("Dialdirect", ("DIALDIRECT", "DIAL DIRECT")),
    ("Youi", ("YOUI",)),
    ("PPS", ("PPS INSURANCE", "PPS PREMIUM")),
    ("Metropolitan", ("METROPOLITAN LIFE", "METLIFE")),
    # Statements often truncate the name ("NAKED INSURANC").
    ("Naked", ("NAKED INSURANCE", "NAKED INSURANC")),
)
# Matched with a non-credit direction only, so claim payouts stay out.
INSURANCE_PHRASES: tuple[str, ...] = (
    "INSURANCE",
    "ASSURANCE",
    "FUNERAL COVER",
    "FUNERAL PLAN",
    "FUNERAL POLICY",
    "LIFE COVER",
    "LIFE POLICY",
)

MEDICAL_AID_GROUPS: MerchantGroups = (
    ("Discovery Health", ("DISCOVERY HEALTH", "DISCOVERY VITALITY")),
    ("Momentum Health", ("MOMENTUM HEALTH",)),
    ("Bonitas", ("BONITAS",)),
    ("Fedhealth", ("FEDHEALTH",)),
    ("Bestmed", ("BESTMED",)),
    ("Medihelp", ("MEDIHELP",)),
    ("Medshield", ("MEDSHIELD",)),
    ("Profmed", ("PROFMED",)),
    ("Polmed", ("POLMED",)),
)
MEDICAL_AID_PHRASES: tuple[str, ...] = ("MEDICAL AID", "MEDICAL SCHEME")

# Gyms bill a membership every month, so they behave like subscriptions.
GYM_GROUPS: MerchantGroups = (
    ("Virgin Active", ("VIRGIN ACTIVE", "VIRGINACTIVE", "VIRGIN ACT NETCASH")),
    ("Planet Fitness", ("PLANET FITNESS",)),
    ("Anytime Fitness", ("ANYTIME FITNESS",)),
)
GYM_PHRASES: tuple[str, ...] = ("GYM MEMBERSHIP", "GYM FEES", "FITNESS CLUB", "HEALTH CLUB")

# Words in a trading name that say what a small merchant sells. Whole words only (see `contains`),
# so "BARBER" never matches "BAR". Kept short on purpose: every word here must be right far more
# often than wrong, and anything ambiguous (KITCHEN-ware shops, "MARKET") is left to the AI.
BUSINESS_TYPE_WORDS: tuple[tuple[str, tuple[str, ...]], ...] = (
    (
        "Restaurants",
        (
            "SUSHI", "BISTRO", "CAFE", "COFFEE", "ESPRESSO", "BAKERY", "GELATO", "PIZZERIA",
            "PIZZA", "STEAKHOUSE", "RESTAURANT", "EATERY", "TRATTORIA", "BRASSERIE", "DINER",
        ),
    ),
    ("Fast Food", ("TAKEAWAY", "TAKE AWAY", "BURGER", "BURGERS", "FISH AND CHIPS", "FISH & CHIPS")),
    (
        "Groceries",
        (
            "SUPERMARKET", "SUPERSTORE", "SUPERETTE", "BUTCHERY", "GREENGROCER", "FRUIT AND VEG",
            "FRUIT & VEG", "MINIMARKET", "MINI MARKET", "FARM STALL",
        ),
    ),
    (
        "Healthcare",
        (
            "CLINIC", "DENTAL", "DENTIST", "OPTOMETRIST", "OPTICAL", "PHYSIOTHERAPY", "PHYSIO",
            "MEDICAL CENTRE", "MEDICAL CENTER", "PATHOLOGY", "HOSPITAL",
        ),
    ),
    ("Entertainment", ("CINEMA", "CINEMAS", "THEATRE", "THEATER", "MUSEUM", "BOWLING")),
    ("Fuel", ("SERVICE STATION", "FILLING STATION")),
    (
        "Personal Care",
        ("HAIR SALON", "HAIRDRESSER", "HAIRDRESSERS", "BARBER", "BARBERS", "BARBERSHOP", "SALON", "NAILS", "NAIL BAR", "BEAUTY", "LASHES", "WAXING"),
    ),
    (
        "Education",
        ("STUDENT FEES", "STUDENT FEE", "UCT STUDENT", "TUITION", "UNISA", "SCHOOL FEES", "UNIVERSITY", "COLLEGE"),
    ),
)

MORE_SUBSCRIPTION_GROUPS: MerchantGroups = (
    # "MULTICHOICE DSTV" and "DSTV SUBSCRIPTION" are one bill; naming both "Dstv"
    # keeps them in one series instead of two alternating ones.
    ("Dstv", ("MULTICHOICE",)),
    ("StarSat", ("STARSAT",)),
    ("iCloud", ("ICLOUD", "APPLE ICLOUD")),
    ("Dropbox", ("DROPBOX",)),
    ("Apple TV", ("APPLE TV",)),
    ("YouTube", ("YOUTUBE", "GOOGLE YOUTUBE")),
    ("Google Play", ("GOOGLE PLAY",)),
    ("Deezer", ("DEEZER",)),
    ("Tidal", ("TIDAL",)),
    ("Audible", ("AUDIBLE",)),
    ("Kindle Unlimited", ("KINDLE UNLIMITED",)),
    ("LinkedIn Premium", ("LINKEDIN PREMIUM",)),
    ("Duolingo", ("DUOLINGO",)),
    ("Headspace", ("HEADSPACE",)),
    ("GitHub", ("GITHUB",)),
    ("Notion", ("NOTION",)),
    ("Overleaf", ("OVERLEAF", "SHARELATEX")),
    ("Squarespace", ("SQUARESPACE",)),
    ("NordVPN", ("NORDVPN",)),
    ("ExpressVPN", ("EXPRESSVPN",)),
    ("Surfshark", ("SURFSHARK",)),
    ("Proton", ("PROTONVPN", "PROTONMAIL", "PROTON AG")),
    ("Midjourney", ("MIDJOURNEY",)),
    ("Claude", ("CLAUDE AI", "ANTHROPIC")),
    ("Perplexity", ("PERPLEXITY",)),
    ("Patreon", ("PATREON",)),
    ("Substack", ("SUBSTACK",)),
    ("Daily Maverick", ("DAILY MAVERICK",)),
    ("News24", ("NEWS24",)),
    ("PlayStation", ("PLAYSTATION", "PSN")),
    ("Xbox", ("XBOX",)),
    ("Nintendo", ("NINTENDO",)),
    ("Twitch", ("TWITCH",)),
    ("Paramount+", ("PARAMOUNT PLUS",)),
    ("HBO Max", ("HBO MAX", "HBO")),
)

# Betting and lottery operators. Matched on outflows only, so a payout stays out.
GAMBLING_GROUPS: MerchantGroups = (
    ("Hollywoodbets", ("HOLLYWOODBETS", "HOLLYWOOD BETS")),
    ("Betway", ("BETWAY",)),
    ("Supabets", ("SUPABETS",)),
    ("Sportingbet", ("SPORTINGBET", "SPORTING BET")),
    ("Sunbet", ("SUNBET", "SUN BET")),
    ("Yesplay", ("YESPLAY", "YES PLAY")),
    ("WSB", ("WSB", "WORLD SPORTS BETTING")),
    ("10bet", ("10BET",)),
    ("Lulabet", ("LULABET",)),
    ("Betwinner", ("BETWINNER",)),
    ("Playabets", ("PLAYABETS",)),
    ("Gbets", ("GBETS",)),
    ("Lottostar", ("LOTTOSTAR",)),
    ("National Lottery", ("NATIONAL LOTTERY", "POWERBALL", "PICK 3", "LOTTO")),
    ("Bet365", ("BET365",)),
    ("Casino", ("CASINO",)),
    ("Bingo", ("BINGO",)),
)

# Credit providers whose repayments leave the account on a schedule. Generic
# loan wording is left out: a home loan or vehicle finance is not this category.
CREDIT_GROUPS: MerchantGroups = (
    ("Payflex", ("PAYFLEX",)),
    ("Mobicred", ("MOBICRED",)),
    ("PayJustNow", ("PAYJUSTNOW", "PAY JUSTNOW")),
    ("Lewis Stores", ("LEWIS STORES",)),
    ("Bayport", ("BAYPORT",)),
    ("Finbond", ("FINBOND",)),
    ("Direct Axis", ("DIRECT AXIS",)),
    ("Moneyline", ("MONEYLINE",)),
    ("Jumo", ("JUMO",)),
    ("Cash Converters", ("CASH CONVERTERS",)),
    ("Wonga", ("WONGA",)),
    ("Fasta", ("FASTA",)),
    ("Bizmula", ("BIZMULA",)),
)

# Premium-rated and network-billed content. Never a bank fee.
PREMIUM_SMS_PHRASES: tuple[str, ...] = (
    "PREMIUM SMS",
    "SMS SUBSCRIPTION",
    "VAS SUBSCRIPTION",
    "MOBILE SUBSCRIPTION",
    "MOBILE CONTENT",
)

# Longer phrases are listed first so "MR D FOOD" wins over "MR D" and
# "UBER EATS" wins over "UBER". Labels are the canonical merchant keys'
# display form. Card-purchase recovery uses this list; it is not a new
# category catalogue.
_RECOGNISED_MERCHANT_GROUPS: MerchantGroups = (
    ("Mr D", ("MR D FOOD", "MRD FOOD", "MR D", "MRD")),
    ("Uber Eats", ("UBER EATS", "UBEREATS", "DLUBER EATS", "DLUBEREATS")),
    ("Pick n Pay", ("PICK N PAY", "PICKNPAY")),
    ("Woolworths", ("WOOLWORTHS",)),
    ("Checkers", ("CHECKERS",)),
    ("Shoprite", ("SHOPRITE",)),
    ("Spar Express", ("SPAR EXPRESS",)),
    ("Spar", ("SPAR",)),
    ("Food Lovers", ("FOOD LOVERS", "FOODLOVERS")),
    ("Nando's", ("NANDO'S", "NANDOS")),
    ("Mugg & Bean", ("MUGG & BEAN", "MUGG AND BEAN")),
    ("Debonairs", ("DEBONAIRS",)),
    ("Pizza Hut", ("PIZZA HUT",)),
    ("Ocean Basket", ("OCEAN BASKET",)),
    ("Kfc", ("KFC",)),
    ("Mcdonald's", ("MCDONALD'S", "MCDONALDS", "MCD")),
    ("Steers", ("STEERS",)),
    ("Wimpy", ("WIMPY",)),
    ("Roman's Pizza", ("ROMAN'S PIZZA", "ROMANS")),
    ("Uber", ("UBER", "DLUBER")),
    ("Bolt", ("BOLT", "DLBOLT")),
    ("Shell", ("SHELL",)),
    ("Engen", ("ENGEN",)),
    ("Totalenergies", ("TOTALENERGIES",)),
    ("Sasol", ("SASOL",)),
    ("Netflix", ("NETFLIX",)),
    ("Spotify", ("SPOTIFY", "SPOTIFYZA")),
    ("Dstv", ("DSTV",)),
    ("Showmax", ("SHOWMAX",)),
    ("CapCut", ("CAPCUT", "CAP CUT", "CAPCUT VIDEO", "GOOGLE CAPCUT")),
    ("Google One", ("GOOGLE ONE", "GOOGLE GOOGL")),
    ("Crunchyroll", ("CRUNCHYROLL", "GOOGLE CRUNCH")),
    ("Bolt.eu", ("BOLT.EU/S/",)),
    ("OpenArt", ("OPENART", "OPEN ART", "OPENART AI")),
    (
        "ChatGPT",
        (
            "CHATGPT",
            "OPENAI CHATGPT",
            "OPENAI *CHATGPT",
            "OPENAI *CHATGPT SUBSCR",
            "AT EPOS AT OPENAI",
            "RECURRING PAYMENT FROM OPENAI",
        ),
    ),
    ("Cursor", ("AI POWERED IDE", "CURSOR AI", "CURSOR EDITOR", "CURSOR")),
    ("Adobe", ("ADOBE", "CREATIVE CLOUD")),
    ("Microsoft", ("MICROSOFT", "OFFICE 365", "M365")),
    ("Discord", ("DISCORD",)),
    ("Canva", ("CANVA",)),
    ("YouTube Premium", ("YOUTUBE PREMIUM", "YOUTUBEPREMIUM", "YOUTUBE MUSIC")),
    ("Prime Video", ("PRIME VIDEO", "AMAZON PRIME")),
    ("Disney+", ("DISNEY PLUS", "DISNEYPLUS", "DISNEY")),
    ("Apple Music", ("APPLE MUSIC",)),
    ("Apple", ("APPLE", "ITUNES", "APP STORE")),
    ("Mr Price", ("MR PRICE", "MRPRICE")),
    ("Takealot", ("TAKEALOT",)),
    ("Shein", ("SHEIN",)),
    ("Temu", ("TEMU",)),
    ("AliExpress", ("ALIEXPRESS", "ALI EXPRESS")),
    ("Zando", ("ZANDO",)),
    ("Superbalist", ("SUPERBALIST",)),
    ("Interpark", ("INTERPARK",)),
    ("CIPC", ("CIPC",)),
    ("CTICC", ("CTICC",)),
    ("Traffic Department", ("TRAFFIC DEPARTMENT", "TRAFFIC DEPARTMEN")),
    ("Wild Coast Go Karts", ("WILD COAST GO KARTS",)),
    ("MTN MoMo", ("MTN MOMO", "MTNMOMO")),
    ("MTN", ("MTN",)),
    ("Vodacom", ("VODACOM",)),
    ("Cell C", ("CELL C", "CELLC")),
    ("Telkom", ("TELKOM",)),
) + (
    INSURER_GROUPS
    + MEDICAL_AID_GROUPS
    + GYM_GROUPS
    + MORE_SUBSCRIPTION_GROUPS
    + GAMBLING_GROUPS
    + CREDIT_GROUPS
)

_RECOGNISED_MERCHANT_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = tuple(
    sorted(
        (
            (_bounded_phrase(phrase), label)
            for label, phrases in _RECOGNISED_MERCHANT_GROUPS
            for phrase in phrases
        ),
        key=lambda item: len(item[0].pattern),
        reverse=True,
    )
)


def recognised_merchant_label(normalized_text: str) -> str | None:
    """Return the canonical merchant label when an existing merchant phrase matches."""
    if not normalized_text:
        return None
    # Google One's card line is often "GOOGLE G1" plus a product code ("G1SK00").
    if re.search(r"GOOGLE\s+G1[A-Z0-9]", normalized_text):
        return "Google One"
    # The subscription path keeps a date after the slash ("BOLT.EU/S/260"). A ride is /O/.
    if "BOLT.EU/S/" in normalized_text:
        return "Bolt.eu"
    for pattern, label in _RECOGNISED_MERCHANT_PATTERNS:
        if pattern.search(normalized_text):
            return label
    return None


def incoming_contains(*phrases: str) -> Callable[[str, str], bool]:
    matcher = contains(*phrases)
    return lambda description, transaction_type: (
        transaction_type == "credit" and matcher(description, transaction_type)
    )


def debit_only(matcher: Callable[[str, str], bool]) -> Callable[[str, str], bool]:
    """Apply a matcher only to money out. An unknown direction never matches."""
    return lambda description, kind: kind == "debit" and matcher(description, kind)


def contains_fragment(*fragments: str) -> Callable[[str, str], bool]:
    """Match known bank-compressed merchant fragments such as S2SAubsSpaza."""
    return lambda description, _transaction_type: any(
        fragment in description for fragment in fragments
    )


def any_of(*matchers: Callable[[str, str], bool]) -> Callable[[str, str], bool]:
    return lambda description, kind: any(matcher(description, kind) for matcher in matchers)


def _outflow(matcher: Callable[[str, str], bool]) -> Callable[[str, str], bool]:
    """Skip credits: refunds, claim payouts and similar are not charges."""
    return lambda description, kind: kind != "credit" and matcher(description, kind)


def _group_phrases(groups: MerchantGroups) -> tuple[str, ...]:
    return tuple(phrase for _label, phrases in groups for phrase in phrases)


_MOBILE_OPERATORS: tuple[str, ...] = ("MTN", "VODACOM", "CELL C", "TELKOM")

# Bank-specific wording for a debit-order collection.
DEBIT_ORDER_MARKERS: tuple[str, ...] = (
    "DEBIT ORDER",
    "ACB DEBIT",
    "NAEDO",
    "DEBICHECK",
    "MAGTAPE DEBIT",
)


_MOBILE_BUNDLE = re.compile(
    r"\b\d+(?:\.\d+)?\s?(?:GB|MB|MINS?|SMS)\b|\bRUSH HOUR\b|\bALL NET\b|\bONNET\b|\bBUNDLE\b|\bTOP[ -]?UP\b"
)
_FAMILY_PAYEES = frozenset(
    {
        "MUM", "MUMMY", "MUMMA", "MOM", "MOMMY", "MAMA", "MOTHER",
        "DAD", "DADDY", "PAPA", "FATHER",
        "BROTHER", "SISTER", "GRAN", "GRANNY", "GRANDMA", "GRANDPA", "AUNT", "AUNTY", "UNCLE",
    }
)
_SAVINGS_LABEL_WORDS = (
    "SAVINGS", "SAVING", "EMERGENCY", "FUND", "INVEST", "TFSA", "TAX FREE", "NOTICE ACCOUNT",
    "FIXED DEPOSIT", "GOAL",
)
# The label, then " - ", then the account number as the normaliser prints it or a short suffix.
_NAMED_ACCOUNT = re.compile(r"^[A-Z][A-Z0-9 '&.]*? - (?:ACCOUNT ID|\d{4})$")
_COMPANY_SUFFIX = re.compile(r"\b(?:PTY LTD|PTY|LTD|INC|CC|NPC)\b")
_FEE_ROW = re.compile(r"^FEE(?![A-Z0-9])")


def _is_fee_row(description: str, _kind: str) -> bool:
    """GoTyme fee rows: ``Fee: ...``, ``Fee - ...``, failed-payment and replacement fees.

    The fee column carries the bank's charge, never the merchant payment, so
    the merchant named in the text must not turn the row into spending.
    """
    if _FEE_ROW.match(description.strip()):
        return True
    return "UNSUCCESSFUL" in description and "INSUFFICIENT FUNDS" in description or any(
        phrase in description for phrase in ("CARD REPLACEMENT FEE", "REPLACEMENT CARD FEE")
    )


_PURCHASE_REVERSAL = contains(
    "REFUND",
    "REVERSAL",
    "REVERSED",
    "CANCELLED",
    "CANCELED",
    "CORRECTION",
)
PURCHASE_REVERSAL_RULE = "description:purchase-reversal"


def is_purchase_reversal_description(description: str | None) -> bool:
    """True when the description says the entry undoes a payment.

    A credit alone is not enough: salary, interest, and other incoming payments
    stay on their own rules.
    """
    text = normalize_for_matching(description) or normalize_description(description)
    return _PURCHASE_REVERSAL(text, "")


def _system_fee_line(description: str, kind: str) -> bool:
    """A fee the statement names only by its shape: a hash line, an ATM fee, or the word itself."""
    if kind == "credit":
        return False
    if description.strip() in {"FEE", "FEES"}:
        return True
    if "#" in description and re.search(r"\bFEE\b", description):
        return True
    return re.search(r"\bATM\b", description) is not None and re.search(r"\bFEE\b", description) is not None


def _bolt_ride(description: str, kind: str) -> bool:
    """Bolt trips, including BOLT.EU/O/. The /S/ path is a subscription, not a ride."""
    if "BOLT.EU/S/" in description:
        return False
    return any_of(contains("BOLT"), contains_fragment("DLBOLT"))(description, kind)


RULES: tuple[Rule, ...] = (
    Rule(
        PURCHASE_REVERSAL_RULE,
        "",
        0.95,
        _PURCHASE_REVERSAL,
        transaction_class="unknown",
    ),
    Rule(
        "merchant:salary-advance",
        "Other Income",
        0.90,
        incoming_contains("SALARY ADVANCE"),
        transaction_class="income",
    ),
    Rule("description:fee-row", "Bank Fees", 0.97, _is_fee_row, transaction_class="bank_fee"),
    # Fees before merchant tokens so "Insufficient Funds Fee: Uber" stays a bank fee.
    Rule(
        "description:service-fee",
        "Bank Fees",
        0.95,
        any_of(
        contains(
            "SMS NOTIFICATION FEE",
            "NOTIFICATION FEE",
            "MONTHLY ACCOUNT ADMIN FEE",
            "ACCOUNT ADMIN FEE",
            "CASH SENT FEE",
            "CASH SEND FEE",
            "SEND MONEY FEE",
            "INSTANT MONEY FEE",
            "E-WALLET FEE",
            "INTERNATIONAL PROCESSING FEE",
            "INTERNATIONAL ONLINE PURCHASE FEE",
            "FOREIGN CURRENCY FEE",
            "FOREX FEE",
            "FX FEE",
            "EXCHANGE RATE FEE",
            "INSUFFICIENT FUNDS FEE",
            "INSUFFICIENT FUNDS CHARGE",
            "NSF FEE",
            "NSF CHARGE",
            # Failed-collection charges printed without the word "fee".
            "NO FUNDS ALERT",
            "INS FUNDS",
            "LIMIT EXCEEDED FEE",
            "SERVICE FEE",
            "BANK FEE",
            "MONTHLY FEE",
            "FACILITY FEE",
            # The bank's own monthly rewards-programme premium (Discovery Bank).
            "VITALITY MONEY PREMIUM",
            "MONTHLY ACC FEE",
            "ACC FEE",
            "ACCOUNT FEE",
            "TRANSACTION FEE",
            "IMMEDIATE PAYMENT FEE",
            "BALANCE ENQUIRY FEE",
            "ATM FEE",
            "OVERDRAFT FEE",
            "OVERDRAFT CHARGE",
            "OVERDRAFT INTEREST",
            "INTEREST CHARGED",
            "DEBIT INTEREST",
            "BANK CHARGES",
            "BANK CHARGE",
            "SERVICE CHARGES",
            "SERVICE CHARGE",
            # Failed or returned debit orders. Wording differs by bank.
            "UNPAID ITEM FEE",
            "UNPAID ITEM CHARGE",
            "UNPAID DEBIT ORDER FEE",
            "UNPAID DEBIT ORDER CHARGE",
            "UNPAID DEBIT FEE",
            "UNPAID FEE",
            "RETURNED ITEM FEE",
            "RETURNED DEBIT FEE",
            "REJECTED DEBIT FEE",
            "REJECTED DEBIT ORDER FEE",
            "REJECTED ITEM FEE",
            "DISHONOURED ITEM FEE",
            "DISHONOURED DEBIT FEE",
            "DISHONORED ITEM FEE",
            "DISHONORED DEBIT FEE",
            "DISHONOUR FEE",
            # Account upkeep.
            "ADMIN FEE",
            "ADMINISTRATION FEE",
            "MANAGEMENT FEE",
            "MAINTENANCE FEE",
            "ACCOUNT MAINTENANCE",
            "STATEMENT FEE",
            "DEBIT ORDER FEE",
            "INTERNET BANKING FEE",
            "ONLINE BANKING FEE",
            "CELLPHONE BANKING FEE",
            # Cards.
            "CARD FEE",
            "FASTER PAYMENT FEE",
            "PAY SHAP FEE",
            "ANNUAL FEE",
            "CREDIT CARD FEE",
            # Cash and ATM. These must beat the cash-withdrawal rule below.
            "ATM/SSD FEE",
            "SSD FEE",
            "INSTANT PAYMENT FEE",
            "INSTANT MONEY FEE",
            "ATM WITHDRAWAL FEE",
            "ATM CASH WITHDRAWAL FEE",
            "ATM CHARGE",
            "ATM BALANCE ENQUIRY",
            "ATM BALANCE INQUIRY",
            "BALANCE ENQUIRY",
            "BALANCE INQUIRY",
            "CASH WITHDRAWAL FEE",
            "CASH WITHDRAWAL CHARGE",
            "CASH ADVANCE FEE",
            "ADVANCE FEE",
            "CASH DEPOSIT FEE",
            "CASH HANDLING FEE",
            "CASHBACK FEE",
            "CASH BACK FEE",
            # Alerts and electronic payments.
            "SMS ALERT FEE",
            "SMS FEE",
            "SMS CHARGE",
            "NOTIFYME FEE",
            "EFT FEE",
            "PAYSHAP FEE",
            "PAY SHAP FEE",
            "SEND MONEY FEE",
            "SENDMONEY FEE",
            "CASHSEND FEE",
            "VAS FEE",
            # Foreign and borrowing costs.
            "INTERNATIONAL TRANSACTION FEE",
            "CURRENCY CONVERSION FEE",
            "INTEREST ON OVERDRAFT",
            "CREDIT CARD INTEREST",
            "INTEREST ON CREDIT CARD",
            "INTEREST DEBIT",
            "INT ON DEBIT",
            "SERVICE FEES",
            "MONTHLY ACCOUNT FEE",
            "PAYMENTS BUNDLE FEE",
            "PYMT FEE",
            "ITEM PAID NO FUNDS",
            "PAID NO FUNDS",
            "ITEM UNPAID",
            "PAYPAL WITHDRAWAL FEE",
            "PAYPAL FEE",
            "DECLINED PURCH",
            "DECLINED ATM",
            "BALANCE ENQ",
        ),
        _system_fee_line,
        ),
        transaction_class="bank_fee",
    ),
    # Interest the bank charged, printed as the single word.
    Rule(
        "description:interest-charged",
        "Bank Fees",
        0.80,
        lambda description, kind: kind == "debit" and description == "INTEREST",
        transaction_class="bank_fee",
    ),
    # Mobile data and voice bundles ("MTN 1.5 GB", "MTN 30 Min All Net", "Rush Hour 150 MB").
    Rule(
        "description:mobile-bundle",
        "Airtime & Data",
        0.92,
        lambda description, kind: kind != "credit"
        and "MOMO" not in description
        and any(_bounded_phrase(operator).search(description) for operator in _MOBILE_OPERATORS)
        and bool(_MOBILE_BUNDLE.search(description)),
    ),
    # A payment to a family member saved under a nickname is a transfer, not a purchase.
    Rule(
        "description:family-payee",
        "Transfers",
        0.85,
        lambda description, _kind: description in _FAMILY_PAYEES,
        transaction_class="person_to_person",
    ),
    # "<name> - <account number>": a transfer to or from a named account. A savings-style name
    # is the customer's own money moving; any other name is a saved beneficiary. A card purchase
    # never looks like this, because it carries the merchant and a card reference instead.
    Rule(
        "description:named-account-savings",
        "Transfers",
        0.88,
        lambda description, _kind: bool(_NAMED_ACCOUNT.match(description))
        and any(word in description for word in _SAVINGS_LABEL_WORDS),
        transaction_class="internal_transfer",
    ),
    Rule(
        "description:named-account-payment",
        "Transfers",
        0.78,
        lambda description, _kind: bool(_NAMED_ACCOUNT.match(description)),
        transaction_class="person_to_person",
    ),
    # Money moving to or from the customer's own investment account is not income or spending.
    Rule(
        "description:investment-account",
        "Savings",
        0.88,
        contains("JUSTINVEST", "JUST INVEST"),
        transaction_class="investment",
    ),
    Rule("merchant:istore", "Shopping", 1.00, _outflow(contains("ISTORE"))),
    Rule("merchant:woolworths", "Groceries", 1.00, contains("WOOLWORTHS")),
    Rule("merchant:checkers", "Groceries", 1.00, contains("CHECKERS")),
    Rule("merchant:shoprite", "Groceries", 1.00, contains("SHOPRITE")),
    Rule("merchant:pick-n-pay", "Groceries", 1.00, contains("PICK N PAY", "PICKNPAY")),
    Rule("merchant:spar", "Groceries", 1.00, contains("SPAR")),
    Rule("merchant:foodlovers", "Groceries", 1.00, contains("FOODLOVERS", "FOOD LOVERS")),
    Rule("merchant:mr-price", "Shopping", 1.00, contains("MR PRICE", "MRPRICE")),
    Rule("merchant:takealot", "Shopping", 1.00, _outflow(contains("TAKEALOT"))),
    # Online-only retailers: a card line from one is an online purchase, never an unknown payee.
    Rule(
        "merchant:online-retailer",
        "Shopping",
        1.00,
        _outflow(contains("SHEIN", "TEMU", "ALIEXPRESS", "ALI EXPRESS", "ZANDO", "SUPERBALIST")),
    ),
    Rule("merchant:wild-coast-go-karts", "Entertainment", 1.00, contains("WILD COAST GO KARTS")),
    Rule(
        "merchant:food-and-spaza",
        "Groceries",
        0.90,
        lambda description, kind: contains("TROPICAL FRUIT", "TROPICAL FOOD")(description, kind)
        or contains_fragment("SPAZA")(description, kind),
    ),
    Rule("merchant:nandos", "Restaurants", 1.00, contains("NANDO'S", "NANDOS")),
    Rule("merchant:mugg-and-bean", "Restaurants", 1.00, contains("MUGG & BEAN", "MUGG AND BEAN")),
    Rule("merchant:debonairs", "Restaurants", 1.00, contains("DEBONAIRS")),
    Rule("merchant:pizza-hut", "Restaurants", 1.00, contains("PIZZA HUT")),
    Rule("merchant:ocean-basket", "Restaurants", 1.00, contains("OCEAN BASKET")),
    Rule("merchant:kfc", "Fast Food", 1.00, contains("KFC")),
    Rule("merchant:mcdonalds", "Fast Food", 1.00, contains("MCDONALDS", "MCDONALD'S", "MCD")),
    Rule("merchant:steers", "Fast Food", 1.00, contains("STEERS")),
    Rule("merchant:wimpy", "Fast Food", 1.00, contains("WIMPY")),
    Rule("merchant:romans", "Fast Food", 1.00, contains("ROMANS", "ROMAN'S PIZZA")),
    Rule(
        "merchant:food-delivery",
        "Fast Food",
        0.95,
        any_of(
            contains("UBER EATS", "MR D FOOD", "MRD FOOD", "MR D", "MRD", "UBEREATS"),
            contains_fragment("DLUBER EATS", "DLUBEREATS"),
        ),
    ),
    Rule("merchant:uber", "Ride Hailing", 1.00, any_of(contains("UBER"), contains_fragment("DLUBER"))),
    # "DL BOLT" and "BOLT.EU/O/" are rides. "BOLT.EU/S/" is the subscription path.
    Rule("merchant:bolt", "Ride Hailing", 1.00, _bolt_ride),
    Rule("merchant:shell", "Fuel", 1.00, contains("SHELL")),
    Rule("merchant:engen", "Fuel", 1.00, contains("ENGEN")),
    # BP is also the bank's own prefix on credits (BP SALARY, BP INTEREST PAID, BP CLIENT PAYMENT),
    # so the fuel brand only counts on money out.
    Rule("merchant:bp", "Fuel", 1.00, debit_only(contains("BP"))),
    Rule("merchant:total", "Fuel", 1.00, contains("TOTALENERGIES")),
    Rule("merchant:sasol", "Fuel", 1.00, contains("SASOL")),
    Rule(
        "merchant:public-transport",
        "Public Transport",
        1.00,
        contains("INTERCAPE", "GREYHOUND", "MYCITI", "GAUTRAIN", "PRASA"),
    ),
    Rule(
        "description:parking",
        "Transport",
        0.90,
        _outflow(contains("PARKING", "INTERPARK")),
    ),
    # Pharmacies and pharmacy chains. Refunds and credits are not charges.
    Rule(
        "description:pharmacy",
        "Healthcare",
        0.90,
        _outflow(contains("PHARMACY", "CLICKS", "DIS CHEM", "DIS-CHEM", "DISCHEM", "MEDIRITE")),
    ),
    # Company registration and traffic fines are fees owed to the state, not shopping. The category
    # may not exist in a given catalogue yet; the result then falls back to Other with the merchant
    # still named.
    Rule(
        "merchant:government-fees",
        "Government & Fees",
        0.90,
        _outflow(
            contains(
                "CIPC", "TRAFFIC DEPARTMENT", "TRAFFIC DEPARTMEN", "TRAFFIC FINE", "TRAFFIC FINES",
                "HOME AFFAIRS", "SARS EFILING",
            )
        ),
    ),
    Rule("merchant:cticc", "Entertainment", 0.80, _outflow(contains("CTICC"))),
    Rule(
        "merchant:airtime-data",
        "Airtime & Data",
        1.00,
        contains(
            "MTN AIRTIME",
            "MTN DATA",
            "MTN PREPAID",
            "PREPAID PURCHASE MTN",
            "PREPAID PURCHASE: MTN",
            "VODACOM AIRTIME",
            "VODACOM DATA",
            "VODACOM PREPAID",
            "PREPAID PURCHASE VODACOM",
            "TELKOM AIRTIME",
            "TELKOM DATA",
            "TELKOM MOBILE",
            "CELL C AIRTIME",
            "CELL C DATA",
            "CELL C PREPAID",
            "AIRTIME ADVANCE",
        ),
    ),
    Rule(
        "description:prepaid-airtime",
        "Airtime & Data",
        0.92,
        lambda description, _kind: (
            "PREPAID" in description
            and any(token in description for token in ("MTN", "VODACOM", "CELL C", "TELKOM"))
        ),
    ),
    Rule("merchant:chatgpt", "Subscriptions", 1.00, contains("CHATGPT", "OPENAI CHATGPT")),
    Rule(
        "merchant:subscriptions",
        "Subscriptions",
        1.00,
        any_of(
        contains(
            "NETFLIX",
            "SPOTIFY",
            "DSTV",
            "SHOWMAX",
            "APPLE.COM/BILL",
            "APPLE COM BILL",
            "GOOGLE *SERVICES",
            "GOOGLE ONE",
            "GOOGLE GOOGL",
            "GOOGLE CRUNCH",
            "CRUNCHYROLL",
            "CAPCUT",
            "OPENART",
            "ADOBE",
            "CREATIVE CLOUD",
            "MICROSOFT",
            "OFFICE 365",
            "M365",
            "DISCORD",
            "CANVA",
            "YOUTUBE PREMIUM",
            "YOUTUBEPREMIUM",
            "YOUTUBE MUSIC",
            "PRIME VIDEO",
            "AMAZON PRIME",
            "DISNEY PLUS",
            "DISNEYPLUS",
            "APPLE MUSIC",
            "CURSOR AI",
            "CURSOR",
            "OPENAI *CHATGPT SUBSCR",
            "AT EPOS AT OPENAI",
            "RECURRING PAYMENT FROM OPENAI",
        ),
            contains_fragment("SPOTIFYZA", "BOLT.EU/S/"),
            lambda description, kind: kind != "credit" and re.search(r"GOOGLE\s+G1[A-Z0-9]", description) is not None,
        ),
    ),
    # Health cover before insurers so "MOMENTUM HEALTH" is not read as life cover.
    Rule(
        "merchant:medical-aid",
        "Healthcare",
        0.92,
        _outflow(
            contains(
                *_group_phrases(MEDICAL_AID_GROUPS),
                *MEDICAL_AID_PHRASES,
            )
        ),
    ),
    Rule(
        "merchant:insurer",
        "Insurance",
        0.92,
        _outflow(contains(*_group_phrases(INSURER_GROUPS), *INSURANCE_PHRASES)),
    ),
    Rule(
        "merchant:gambling",
        "Gambling",
        0.92,
        _outflow(contains(*_group_phrases(GAMBLING_GROUPS))),
    ),
    Rule(
        "merchant:credit-provider",
        "Loans & Credit",
        0.90,
        _outflow(contains(*_group_phrases(CREDIT_GROUPS))),
    ),
    Rule(
        "merchant:gym",
        "Subscriptions",
        0.88,
        _outflow(contains(*_group_phrases(GYM_GROUPS), *GYM_PHRASES)),
    ),
    Rule(
        "merchant:subscriptions-extended",
        "Subscriptions",
        0.92,
        _outflow(contains(*_group_phrases(MORE_SUBSCRIPTION_GROUPS))),
    ),
    Rule(
        "description:premium-sms",
        "Subscriptions",
        0.88,
        _outflow(contains(*PREMIUM_SMS_PHRASES)),
    ),
    Rule(
        "description:mobile-network-billing",
        "Airtime & Data",
        0.90,
        lambda description, kind: kind != "credit"
        and "MOMO" not in description
        and any(
            _bounded_phrase(operator).search(description) for operator in _MOBILE_OPERATORS
        )
        and any(
            _bounded_phrase(phrase).search(description)
            for phrase in (
                "CONTRACT",
                "DEBIT ORDER",
                "MONTHLY BILL",
                "INVOICE",
                "BUNDLE",
                "TOP UP",
                "TOPUP",
                "RECHARGE",
                "VOUCHER",
                "AIRTIME",
                "OUT OF BUNDLE",
            )
        ),
    ),
    Rule(
        "description:airtime-wording",
        "Airtime & Data",
        0.90,
        _outflow(
            contains(
                "AIRTIME",
                "TALKTIME",
                "TALK TIME",
                "PREPAID DATA",
                "PREPAID VOUCHER",
                "PREPAID BUNDLE",
                "DATA TOP UP",
                "DATA TOPUP",
                "DATA VOUCHER",
                "DATA RECHARGE",
                "SMS BUNDLE",
                "VOICE BUNDLE",
                "OUT OF BUNDLE",
            )
        ),
    ),
    Rule("description:data-bundle", "Airtime & Data", 0.95, contains("DATA BUNDLE")),
    Rule(
        "description:vas-mobile-purchase",
        "Airtime & Data",
        0.92,
        any_of(contains("VAS PURCHASE", "VAS MOBILE PURCHASE", "MTN MOBILE")),
    ),
    Rule(
        "description:mobile-purchase-phone",
        "Airtime & Data",
        0.88,
        lambda description, _kind: (
            "MOBILE PURCHASE" in description
            and any(
                token in description
                for token in ("PHONE", "AIRTIME", "DATA", "MTN", "VODACOM", "CELL C", "TELKOM")
            )
            and recognised_merchant_label(description) is None
        ),
    ),
    Rule(
        "description:cash-withdrawal",
        "Cash Withdrawal",
        0.95,
        contains(
            "CASH WITHDRAWAL",
            "ATM WITHDRAWAL",
            "CASH OUT",
            "ATM CASH",
            "CASH AT ATM",
            "ATM W/D",
            "CASH ADVANCE",
            "CASHSEND",
            "CASH SEND",
        ),
    ),
    # Money moved between the holder's own accounts (Discovery: card repayments from the cheque account).
    Rule(
        "description:inter-account-transfer",
        "Transfers",
        0.90,
        contains("INTER ACCOUNT TRANSFER"),
        transaction_class="internal_transfer",
    ),
    # A card's own payment of its overdue amount, received on the card (Discovery).
    Rule(
        "description:card-payment-overdue",
        "Transfers",
        0.90,
        contains("PAYMENT OF OVERDUE AMOUNT"),
        transaction_class="internal_transfer",
    ),
    # Private-bank wording: money moved between the customer's own accounts.
    Rule(
        "description:own-account-move",
        "Transfers",
        0.90,
        lambda description, _kind: (
            description in {"SAVINGS", "CASH MANAGEMENT"}
            or description.startswith(("OWN ACCOUNT", "LINKED ACCOUNT", "CASH MANAGEMENT "))
        ),
        transaction_class="internal_transfer",
    ),
    # Faster Payments and rent go to other people, so they are not purchases.
    Rule(
        "description:faster-payment-to-person",
        "Transfers",
        0.88,
        lambda description, kind: (
            kind == "debit"
            and (
                "(FP)" in description
                or description in {"RENT"}
                or description.startswith("DEPOSIT LANDLORD")
            )
        ),
        transaction_class="person_to_person",
    ),
    # A payment whose own wording says it is rent is a housing cost, not an
    # unidentified payee. Bounded match, so CURRENT and RENTAL do not qualify.
    Rule(
        "description:rent-payment",
        "Rent",
        0.88,
        lambda description, kind: kind == "debit"
        and contains("RENT")(description, kind)
        and description != "RENT",
    ),
    # Absa wording: "DIGITAL TRANSF" moves money between the customer's own accounts;
    # "DIGITAL PAYMENT" pays another customer.
    Rule(
        "description:absa-digital-transfer",
        "Transfers",
        0.88,
        contains("DIGITAL TRANSF"),
        transaction_class="internal_transfer",
    ),
    Rule(
        "description:absa-digital-payment",
        "Transfers",
        0.88,
        lambda description, kind: kind != "credit" and "DIGITAL PAYMENT" in description,
        transaction_class="person_to_person",
    ),
    Rule(
        "description:banking-app-internal-transfer",
        "Transfers",
        0.90,
        lambda description, kind: (
            "BANKING APP" in description
            and "TRANSFER" in description
            and any(
                token in description
                for token in (
                    "MAIN ACCOUNT",
                    "PRIMARY ACCOUNT",
                    "OWN ACCOUNT",
                    "GOALSAVE",
                    "LIVE BETTER",
                    "SAVINGS ACCOUNT",
                    "TO SAVINGS",
                    "FROM SAVINGS",
                )
            )
        ),
        transaction_class="internal_transfer",
    ),
    Rule(
        "description:banking-app-savings-transfer",
        "Transfers",
        0.92,
        lambda description, _kind: (
            "BANKING APP" in description
            and "TRANSFER" in description
            and "SAVINGS" in description
        ),
        transaction_class="internal_transfer",
    ),
    Rule(
        "description:banking-app-transfer",
        "Transfers",
        0.88,
        lambda description, _kind: (
            "BANKING APP" in description
            and "TRANSFER" in description
            and "PAYSHAP" not in description
            and "PAYMENT" not in description
            and "SAVINGS" not in description
        ),
        transaction_class="person_to_person",
    ),
    Rule(
        "description:payment-to-beneficiary",
        "Transfers",
        0.90,
        lambda description, kind: (
            kind == "debit"
            and description.startswith("PAYMENT TO ")
            and any(token in description for token in ("MOBILE NO", "ACCOUNT NO"))
        ),
        transaction_class="person_to_person",
    ),
    Rule(
        "description:eft-outgoing",
        "Transfers",
        0.88,
        lambda description, kind: (
            kind == "debit"
            and "EFT" in description
            and "FEE" not in description
            and "PURCHASE" not in description
        ),
        transaction_class="person_to_person",
    ),
    Rule(
        "description:goalsave",
        "Transfers",
        0.95,
        contains("GOALSAVE"),
        transaction_class="internal_transfer",
    ),
    Rule(
        "description:live-better",
        "Transfers",
        0.93,
        contains("LIVE BETTER", "ROUND-UP TRANSFER", "ROUND UP TRANSFER", "INTEREST SWEEP"),
        transaction_class="internal_transfer",
    ),
    Rule(
        "description:savings-transfer",
        "Transfers",
        0.92,
        lambda description, _kind: "TRANSFER" in description
        and any(token in description for token in ("SAVINGS", "LIVE BETTER")),
        transaction_class="internal_transfer",
    ),
    Rule(
        "description:fixed-deposit",
        "Savings",
        0.95,
        contains("FIXED DEPOSIT"),
        transaction_class="savings",
    ),
    Rule(
        "description:money-transferred",
        "Transfers",
        0.92,
        lambda description, _kind: (
            "MONEY TRANSFERRED" in description
            and bool(
                description.replace("MONEY TRANSFERRED IN FOR", "")
                .replace("MONEY TRANSFERRED OUT FROM", "")
                .replace("MONEY TRANSFERRED IN", "")
                .replace("MONEY TRANSFERRED OUT", "")
                .strip(" -/")
            )
            and not any(
                token in description
                for token in (
                    "GOALSAVE",
                    "LIVE BETTER",
                    "ROUND-UP TRANSFER",
                    "ROUND UP TRANSFER",
                    "INTEREST SWEEP",
                    "FIXED DEPOSIT",
                )
            )
        ),
        transaction_class="person_to_person",
    ),
    Rule(
        "description:person-payment",
        "Transfers",
        0.92,
        contains(
            "SENDMONEY",
            "SEND MONEY",
            "PAY BENEFICIARY",
            "PAYSHAP",
            "PAY SHAP",
            "PAY BY SHAP",
            "PAY BY SHAPID",
            "IMMEDIATE PAYMENT",
            "EXTERNAL PAYSHAP",
            "EXTERNAL PAYMENT",
            "CASH SENT",
            "CAPITEC PAY",
        ),
        transaction_class="person_to_person",
    ),
    Rule(
        "description:payment-received",
        "Other Income",
        0.80,
        incoming_contains("PAYMENT RECEIVED"),
        transaction_class="income",
    ),
    Rule(
        "description:online-mtn",
        "Airtime & Data",
        0.90,
        contains("ONLINE PURCHASE: MTN", "ONLINE PURCHASE MTN"),
    ),
    Rule(
        "description:interest-received",
        "Other Income",
        0.90,
        incoming_contains("INTEREST RECEIVED", "INTEREST EARNED"),
        transaction_class="income",
    ),
    Rule(
        "description:electricity",
        "Utilities",
        0.90,
        contains("ELECTRICITY", "ESKOM", "PREPAID POWER"),
    ),
    Rule(
        "merchant:salary",
        "Salary",
        1.00,
        incoming_contains("SALARY", "PAYROLL", "WAGES", "MONTHLY SALARY"),
        transaction_class="income",
    ),
    # A credit from a registered company that is not a refund (refund wording is caught first)
    # is payment for work: salary, fees or an invoice. It is income, not an unknown transfer.
    Rule(
        "description:company-payment-received",
        "Other Income",
        0.70,
        lambda description, kind: kind == "credit"
        and bool(_COMPANY_SUFFIX.search(description)),
        transaction_class="income",
    ),
    # Trading-name words that say what kind of business a small, unlisted merchant is, e.g.
    # "Andys Sushi Bar" or "Yoco *Moro Gelato". Deliberately last among named rules and below
    # the 0.85 merchant-memory threshold: a word is a hint, never a verified merchant.
    *(
        Rule(
            f"description:business-type:{category.casefold()}",
            category,
            0.80,
            _outflow(contains(*words)),
        )
        for category, words in BUSINESS_TYPE_WORDS
    ),
    # Last resort for collections nothing above could name. The class is known
    # (a recurring outflow someone is entitled to collect); the category is not.
    Rule(
        "description:debit-order",
        "Other",
        0.88,
        _outflow(contains(*DEBIT_ORDER_MARKERS)),
    ),
)
