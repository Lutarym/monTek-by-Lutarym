# monTek by Lutarym

[Deutsch](README.md) | [English](README.en.md) | **Français** | [Español](README.es.md) | [日本語](README.ja.md)

Intégration Home Assistant pour le support de plafond TV motorisé monTEK. Elle commande le support directement par le réseau local (protocole Tuya 3.5, TinyTuya), sans le cloud Tuya.

## Installation

### Avec HACS

1. Ouvrir HACS, puis le menu en haut à droite, puis *Dépôts personnalisés* (*Custom repositories*)
2. Saisir l’URL `https://github.com/Lutarym/monTek-by-Lutarym`, catégorie *Intégration*
3. Rechercher *monTek by Lutarym* et l’installer
4. Redémarrer Home Assistant

### Manuellement

Copier le dossier `custom_components/montek_tv_mount` dans le répertoire `config`, de sorte que le chemin `config/custom_components/montek_tv_mount/manifest.json` existe. Redémarrer ensuite Home Assistant.

## Configuration

1. Attribuer une adresse IP fixe au support dans le routeur.
2. Paramètres > Appareils et services > Ajouter une intégration > **monTek by Lutarym**.
3. Saisir l’adresse IP (*IP address*), l’identifiant de l’appareil (*Device ID*) et la clé locale (*Local key*). La vérification lit seulement l’état, le support ne bouge pas.

La section [Trouver le Device ID et la clé locale](#trouver-le-device-id-et-la-clé-locale) explique où obtenir ces deux valeurs. Home Assistant enregistre la clé dans sa configuration, elle figure donc aussi dans les sauvegardes.

L’adresse IP et la clé locale peuvent être modifiées plus tard avec « Reconfigurer ».

## Trouver le Device ID et la clé locale

Les deux se trouvent sur la plateforme de développement Tuya. L’accès est gratuit et n’est nécessaire qu’une seule fois ; l’intégration fonctionne ensuite sans cloud. Tuya modifie parfois ses menus, certains noms peuvent donc différer (état : janvier 2027).

### 1. Associer le support dans l’application

Le support doit être configuré dans l’application **Smart Life** ou **Tuya Smart**, avec un vrai compte et non en tant qu’invité.

### 2. Créer un compte développeur et un projet

1. S’inscrire sur [iot.tuya.com](https://iot.tuya.com/). Il s’agit d’un compte distinct, les identifiants de l’application ne fonctionnent pas ici.
2. Choisir *Cloud* > *Development* > **Create Cloud Project**.
3. Saisir un nom quelconque et choisir **Smart Home** pour *Industry* et pour *Development Method*.
4. Pour *Data Center*, choisir la région du compte de l’application. Pour la France, c’est normalement **Central Europe Data Center**, pour le Canada **Western America Data Center**. Tuya publie une [liste de tous les pays](https://github.com/tuya/tuya-home-assistant/blob/main/docs/regions_dataCenters.md).
5. Confirmer les services API proposés. **IoT Core** doit en faire partie.

### 3. Lier le compte de l’application

1. Dans le projet, ouvrir l’onglet *Devices*, puis **Link Tuya App Account** (ou *Link App Account*) > **Add App Account**. Un code QR s’affiche.
2. Dans l’application, ouvrir le scanner en haut à droite de l’onglet *Moi* (*Me*), scanner le code QR et confirmer.
3. Si la question est posée, choisir *Automatic* et *Read Only Status*. Cela suffit pour lire les valeurs.

### 4. Copier le Device ID

Le support apparaît maintenant dans la liste des appareils de l’onglet *Devices*, en général sous le nom « Motorized TV Solution ». La colonne **Device ID** contient l’identifiant de l’appareil.

### 5. Récupérer la clé locale

1. Ouvrir *Cloud* > **API Explorer** et sélectionner en haut le même centre de données que dans le projet.
2. Sous *Device Management*, choisir **Query Device Details**.
3. Saisir l’identifiant de l’appareil dans `device_id` et appuyer sur **Submit Request**.
4. Dans la réponse, le champ **`local_key`** se trouve sous `result` :

```json
{
  "result": {
    "id": "VOTRE_DEVICE_ID",
    "local_key": "VOTRE_CLE_LOCALE"
  },
  "success": true
}
```

Copier la valeur sans les guillemets. Elle comporte exactement 16 caractères et peut contenir des caractères spéciaux.

**Garder la clé locale secrète.** Toute personne qui la connaît et se trouve sur le même réseau peut commander le support. Ne pas la publier dans des captures d’écran, des tickets ou des forums.

### En cas de problème

| Problème | Solution |
|---|---|
| Aucun appareil dans la liste | Le plus souvent, le centre de données est incorrect. En ajouter un autre au projet, par exemple *Western Europe*, et lier à nouveau le compte de l’application. |
| Impossible de scanner le code QR | Recharger la page. Désactiver les extensions de mode sombre du navigateur. |
| `No permissions` ou abonnement expiré | L’essai gratuit de *IoT Core* est limité dans le temps. Demander **Extend Trial Period** sous *Cloud* > *Cloud Services* > *IoT Core*. Une intégration déjà configurée continue de fonctionner sans prolongation. |
| L’intégration signale plus tard une clé incorrecte | Une nouvelle association dans l’application crée une nouvelle clé locale. Répéter l’étape 5 et saisir la nouvelle clé dans Home Assistant. |

## Commandes

L’interface de l’intégration est disponible en allemand et en anglais. Les noms anglais des boutons sont indiqués ici avec leur signification.

| Bouton | Signification | DP | Valeur |
|---|---|---|---|
| Up | Monter | 101 | `move_up` |
| Down | Descendre | 101 | `move_down` |
| Stop | Arrêter | 101 | `move_stop` |
| Default position | Position par défaut | 101 | `move_default` |
| Center position | Position centrale | 103 | `recall_home` |
| Recall position 1–3 | Rappeler la position 1 à 3 | 103 | `recall1`–`recall3` |
| Save position 1–3 | Enregistrer la position 1 à 3 | 103 | `mem1`–`mem3` |

**Remarque :** le fonctionnement de « Default position » peut dépendre du modèle. Sur un support portant l’identifiant `P:PLB-M07 T:2025.06`, ce bouton n’a déclenché aucun mouvement ; tous les autres boutons y fonctionnent.

Deux capteurs de diagnostic signalent en plus l’erreur 1 et l’erreur 2 (DP 105).

**Utiliser la mémoire :** amener le support à la position voulue, appuyer sur « Stop », puis sur « Save position 1 ». L’emplacement est écrasé sans confirmation. C’est pourquoi les boutons d’enregistrement se trouvent sous « Configuration » sur la page de l’appareil et non sur le tableau de bord automatique.

## Comportement

- Le démarrage, le rechargement et l’interrogation ne font que lire des données. Une commande n’est envoyée que lorsqu’un bouton est actionné.
- « Up » et « Down » déplacent le support jusqu’à ce que « Stop » soit actionné ou que le support s’arrête de lui-même.
- Les commandes de mouvement et d’enregistrement sont envoyées une seule fois. Si la confirmation manque, un message d’erreur s’affiche au lieu d’un second mouvement.
- « Stop » envoie `move_stop`, jamais `cancel`, jusqu’à trois fois en l’absence de confirmation. Le bouton reste utilisable même après une interrogation échouée. Sans connexion réseau, il ne peut pas arrêter le support : garder la télécommande à portée de main.
- L’état est lu toutes les 30 secondes. Si le support est injoignable, les autres boutons sont « indisponibles » jusqu’à ce qu’il réponde à nouveau.
- La position, les fins de course et le mouvement ne sont pas affichés, car le support ne les a pas transmis jusqu’à présent.
