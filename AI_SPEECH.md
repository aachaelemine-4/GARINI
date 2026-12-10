# Analyse de récitation et synthèse vocale

## 1. Objectif

Comparer la récitation de l'enfant à un texte de référence fourni par le parent, puis afficher des indicateurs utiles :
- transcription;
- score global si le fournisseur le fournit;
- précision;
- complétude;
- fluidité;
- mots omis, ajoutés ou mal prononcés si disponibles;
- retour simple et encourageant.

Le résultat est une estimation, pas une note scolaire officielle.

## 2. Langues

Les contenus doivent pouvoir être en arabe et en français. La langue doit être choisie ou détectée de façon fiable pour chaque tâche. Ne pas supposer qu'un même endpoint, locale ou modèle convient à tous les dialectes.

Pour l'arabe, distinguer arabe standard et dialectes. La prise en charge d'un dialecte mauritanien ne doit pas être promise sans test explicite.

## 3. Azure AI Speech — option à tester, pas encore validée

Azure Pronunciation Assessment est une piste intéressante parce qu'il propose une évaluation liée à un texte de référence et peut fournir plusieurs métriques de prononciation selon la langue et les paramètres.

Avant de l'adopter :
1. créer/valider le compte Azure;
2. vérifier les locales exactes supportées pour l'évaluation de prononciation;
3. tester une récitation française réelle;
4. tester une récitation arabe réelle;
5. tester des voix d'enfants, accents, bruits de fond et microphones différents;
6. vérifier les limites, tarifs et conditions de conservation des données;
7. vérifier la latence et le comportement sur les audios longs;
8. confirmer que les erreurs/mots omis nécessaires au produit sont réellement disponibles pour les locales retenues.

Ne pas supposer que toutes les métriques sont disponibles pour toutes les langues. Ne pas coder Azure comme dépendance obligatoire avant décision de l'utilisatrice.

Documentation officielle :
- https://learn.microsoft.com/azure/ai-services/speech-service/how-to-pronunciation-assessment
- https://learn.microsoft.com/azure/ai-services/speech-service/language-support
- https://azure.microsoft.com/products/ai-services/ai-speech

## 4. Alternative si Azure ne convient pas

Un service de transcription multilingue peut fournir le texte reconnu et des informations mot à mot. Le backend peut alors comparer la transcription au texte de référence (alignement de séquences / distance d'édition) pour repérer des substitutions, omissions et ajouts.

Attention : la confiance de transcription n'est pas une note de prononciation. Ne pas la présenter comme telle.

## 5. Architecture logicielle

Créer une interface fournisseur abstraite, par exemple :
- `SpeechProvider`
- `AzureSpeechProvider` uniquement après validation
- autre adaptateur ultérieur si nécessaire.

Les vues Django ne doivent pas contenir directement les détails du SDK fournisseur. Un service applicatif reçoit :
- audio;
- texte de référence;
- langue/locale;
- identifiant de tentative.

Il renvoie un résultat normalisé et documenté.

## 6. Gestion des erreurs

- état `PENDING`, puis `PROCESSING`, puis `SUCCESS` ou `FAILED`;
- timeout contrôlé;
- pas de boucle de retry infinie;
- erreurs techniques conservées côté serveur de manière sûre;
- message compréhensible côté enfant;
- possibilité de réessayer;
- aucun score inventé ou estimé arbitrairement en cas d'échec.

## 7. Synthèse vocale

L'audio généré à partir du texte est une fonction séparée de l'analyse de récitation. Elle dépend du fournisseur et des voix/langues disponibles. Ne pas générer automatiquement un audio à partir de n'importe quel PDF ou image sans OCR/extraction de texte réellement implémenté.

## 8. Vie privée

- Ne transmettre au fournisseur que les données nécessaires.
- Informer le parent que l'audio est traité par un service tiers.
- Ne pas conserver l'audio plus longtemps que nécessaire.
- Ne jamais utiliser les audios pour entraîner un modèle sans consentement explicite et base légale adaptée.
