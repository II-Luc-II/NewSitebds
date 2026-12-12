from django.conf import settings

SERVICES = {
    'site-vitrine': {
        'name': 'Site vitrine', 'choice': 'Site Vitrine',
        'intro': 'Présentez votre activité et facilitez la prise de rendez-vous depuis un téléphone.',
        'example': 'Un artisan montre ses chantiers par commune. Le visiteur choisit une prestation et joint les détails de son projet à sa demande.',
        'scope': ['Pages de présentation', 'Galerie de réalisations', 'Formulaire de contact'],
        'cost': 'Le nombre de pages, la rédaction des textes et les langues à prévoir influencent le budget.',
        'tech': 'Avec Django, vous pouvez publier vos réalisations depuis une interface privée.',
    },
    'e-commerce': {
        'name': 'Boutique en ligne', 'choice': 'Site e-commerce',
        'intro': 'Passez du catalogue à la commande avec un parcours adapté à vos produits.',
        'example': 'Une boutique propose le retrait sur place. Les clients choisissent leur créneau et le commerçant retrouve les commandes à préparer.',
        'scope': ['Catalogue et variantes', 'Panier et paiement', 'Suivi des commandes'],
        'cost': 'Le volume du catalogue, les modes de livraison et la synchronisation des stocks déterminent le travail à prévoir.',
        'tech': 'Les API relient la boutique au prestataire de paiement et à vos outils de gestion.',
    },
    'application-metier': {
        'name': 'Application métier', 'choice': 'Application web',
        'intro': 'Centralisez les dossiers, les tâches et les échanges de votre équipe dans un outil sur mesure.',
        'example': 'Une équipe de terrain remplace ses feuilles de calcul par un planning partagé. Chaque technicien retrouve ses interventions sur mobile.',
        'scope': ['Comptes et droits d’accès', 'Tableau de bord', 'Import et export de données'],
        'cost': 'Les profils utilisateurs, les règles de gestion et la reprise de vos données font varier le budget.',
        'tech': 'Python et Django permettent de traduire vos règles métier en contrôles automatiques.',
    },
    'automatisation': {
        'name': 'Automatisation et maintenance', 'choice': 'Automatisation',
        'intro': 'Réduisez les saisies répétitives et faites évoluer vos logiciels existants.',
        'example': 'Chaque semaine, un script regroupe les exports de plusieurs agences et signale les lignes à vérifier avant de produire le rapport.',
        'scope': ['Audit de l’existant', 'Connexion entre logiciels', 'Tests et maintenance'],
        'cost': 'Le devis dépend des accès disponibles, des formats de fichiers et de la fréquence des interventions.',
        'tech': 'Des scripts Python traitent les fichiers et consignent les erreurs pour faciliter le suivi.',
    },
}

# Tarifs publics facultatifs, avec devise et mention fiscale fournies par BDS.
for slug, service in SERVICES.items():
    service['price'] = settings.BDS_PRICES.get(slug, '')
