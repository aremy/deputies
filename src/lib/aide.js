// Glossaire de tout ce qui n'est pas un indicateur individuel (ceux-là sont dans metrics.js).
// t : nom, l : [définition], w : pourquoi c'est utile.
import { aide } from './metrics.js'
const a = (t, d, w) => ({ t, l: [d], w })

export const A = {
  // Familles d'indicateurs : palmarès, onglets de la page Députés, sections d'une fiche.
  'Présence': a('Présence', 'Qui prend part aux votes, aux réunions de commission et aux débats.', "Être présent est la première attente envers un élu, mais aucun chiffre ne suffit seul : lisez la participation, la commission et les jours actifs ensemble."),
  'Votes': a('Votes', "Comment chacun vote quand il ou elle vote : avec son groupe, contre lui, ou en s'abstenant.", 'Fait apparaître les francs-tireurs, les fidèles et les revirements, que les étiquettes politiques cachent.'),
  'Parole': a('Parole', "Qui parle, combien, sur quel ton et avec quelles réactions, d'après les comptes rendus de séance.", 'La parole en séance est la partie la plus visible du travail parlementaire, pas forcément la plus efficace.'),
  'Production': a('Production', "Les textes et les questions déposés, et ce qu'ils deviennent.", "Distingue le volume de l'effet : déposer beaucoup et faire adopter sont deux choses différentes."),
  'Profil': a('Profil', "L'âge, l'expérience et les intérêts déclarés à la HATVP.", "Aide à savoir d'où parle un élu et à repérer d'éventuels conflits d'intérêts."),
  'Intérêts et parcours': a('Intérêts et parcours', 'Ce que les élus déclarent à la HATVP, et leur parcours.', "Aide à savoir d'où parle un élu et à repérer d'éventuels conflits d'intérêts."),
  proximites: a('Proximités', "Les collègues dont les votes et les signatures ressemblent le plus aux siens.", "Montre des affinités que l'étiquette ne dit pas. Voter pareil ne prouve ni amitié ni entente."),

  // Vote
  scrutin: a('Scrutin public', "Vote dont le détail est publié, nom par nom. La plupart des votes ont lieu à main levée et ne laissent aucune trace individuelle.", "C'est la seule façon de savoir qui a voté quoi."),
  pour: a('Pour', 'Nombre de députés ayant voté pour, délégations comprises.', "À rapprocher des 577 sièges : beaucoup de décisions se prennent à quelques dizaines."),
  contre: a('Contre', 'Nombre de députés ayant voté contre, délégations comprises.', "Un écart faible avec les « pour » signale un vote qui pouvait basculer."),
  abstvote: a('Abstentions', "Députés ayant choisi de ne voter ni pour ni contre. Leur voix ne compte pas dans le résultat.", "Une abstention massive peut laisser passer un texte sans l'approuver."),
  absents: a('Absents', "Membres du groupe n'ayant pas pris part au vote.", "Permet de voir si un groupe avait de quoi changer l'issue."),
  positions: a('Position de chaque groupe', "P : pour, C : contre, A : abstention. C'est le choix majoritaire parmi les votants du groupe. Vide : aucun votant ou égalité.", "Donne d'un coup d'œil les alliances, texte par texte."),
  repartition: a('Répartition', 'Vert : pour. Rouge : contre. Ocre : abstention. Gris : pas de vote.', 'Montre à la fois la position du groupe, ses divisions et ses absents.'),
  flip: a("L'absence a compté", "Groupes dont les absents auraient suffi à inverser le résultat, s'ils avaient tous voté comme leur majorité.", "Mesure le prix de l'absence. C'est théorique : si un groupe se mobilise, les autres aussi."),
  rebelles: a('Votes contre la ligne du groupe', 'Députés dont le vote diffère du choix majoritaire de leur groupe.', 'Repère les désaccords internes sur un texte précis.'),
  accord: a('Accord entre groupes', 'Part des scrutins où les deux groupes ont la même position majoritaire.', "Révèle les alliances réelles. Attention : deux opposants peuvent voter « contre » pour des raisons opposées."),
  carte: a('Carte des votes', "Calculée uniquement à partir des votes, sans connaître les étiquettes. Deux points proches votent souvent pareil.", "Montre si les groupes sont soudés et qui se trouve entre deux camps."),

  // Sort des amendements
  adopte: a('Adopté', "L'amendement a été voté et modifie le texte à ce stade.", "C'est l'effet concret, même si une étape suivante peut encore l'annuler."),
  rejete: a('Rejeté', 'Mis aux voix et repoussé.', "Montre les propositions débattues mais minoritaires."),
  tombe: a('Tombé', "Devenu sans objet, souvent parce qu'un autre amendement ou la suppression de l'article l'a précédé.", "N'est pas un échec de son auteur : il n'a pas été voté."),
  retire: a('Retiré', 'Son auteur a renoncé avant le vote, souvent après une réponse ou une promesse du Gouvernement.', "Signale fréquemment une négociation ou un amendement d'appel."),
  nonsoutenu: a('Non soutenu', "Personne n'était là pour le défendre quand son tour est venu.", 'Trace de l’absence, ou d’un dépôt sans suite.'),
  irrecevable: a('Irrecevable', "Écarté avant le débat, par exemple parce qu'il crée une dépense publique ou s'éloigne du texte.", 'Un nombre élevé peut révéler des dépôts mal calibrés ou une stratégie d’affichage.'),
  attente: a('En attente', "Pas encore examiné, ou sort non publié.", "À écarter avant de comparer des taux d'adoption."),

  // Liens
  copains: a('Complices transpartisans', "Paires de groupes différents qui cosignent bien plus de textes que la moyenne entre leurs deux groupes.", "Fait ressortir les coopérations personnelles, au-delà des alliances de partis."),
  surprise: a('Votes étonnamment proches', "Paires de groupes différents dont l'accord dépasse le plus celui de leurs groupes.", "Repère ceux qui votent à contre-courant de leur camp."),
  volume: a('Cosignatures en volume', 'Paires de groupes différents ayant le plus de textes cosignés, en nombre brut.', 'Montre le travail commun régulier. Les groupes qui cosignent en bloc y pèsent beaucoup.'),
  jumeaux: a('Jumeaux de vote', 'Paires du même groupe aux votes les plus identiques.', "Donne la mesure de la discipline de groupe."),
  brouilles: a('Faux frères', 'Paires du même groupe qui votent le moins souvent pareil.', 'Montre les lignes de fracture internes.'),
  duels: a('Duels verbaux', 'Qui interpelle le plus qui en séance, entre groupes différents.', 'Révèle les rivalités personnelles, que les votes ne montrent pas.'),
  cosignes: a('Textes cosignés', "Amendements et propositions portant les deux signatures.", 'Signer ensemble demande un minimum de contact ou de coordination.'),
  identiques: a('Votes identiques', "Part des scrutins où les deux ont voté la même chose, parmi ceux où les deux se sont exprimés. n.d. : trop peu de votes communs.", "Mesure la proximité politique réelle."),
  attendu: a('Attendu', "Taux d'accord habituel entre les groupes des deux députés.", "Sert de référence : c'est l'écart avec ce chiffre qui est surprenant."),
  norme: a('Par rapport à la norme', "Nombre de cosignatures de la paire, divisé par la moyenne des paires de leurs deux groupes (relevée un peu pour ne pas gonfler les petits nombres).", "Plus le chiffre est élevé, plus la paire se distingue de ce qui est habituel entre ces groupes."),
  reseau: a('Le réseau', "Chaque point est un député, chaque trait une cosignature fréquente entre groupes différents. Plus il est épais, plus elle est forte.", 'Montre par où passent les ponts entre les camps.'),
  cog: a('Cosignatures entre groupes', 'Nombre de paires de signatures partagées, selon le groupe de chacun le jour de la signature.', 'Montre quels groupes travaillent ensemble. Les grands groupes ont mécaniquement plus de paires.'),

  // Débats
  frequence: a("Fréquence d'un mot", "Nombre de fois où il est prononcé pour 100 000 mots. Ce rapport permet de comparer un petit groupe à un grand.", "Montre qui s'empare d'un sujet et quand."),
  tonalite: a('Tonalité', "Part de mots courtois, alarmistes ou hostiles, d'après trois listes publiées dans la méthode.", "Suit le climat des débats dans le temps. L'ironie et les citations échappent au comptage."),
  vides: a("Dénoncer l'hémicycle vide", "Prises de parole qui évoquent les bancs vides ou les absents, avec la participation de l'orateur.", "Permet de comparer le reproche et la pratique de celui qui le fait."),
  tics: a('Expressions toutes faites', "Formules récurrentes repérées dans les comptes rendus.", "Montre le langage commun de l'Assemblée, et ses tics."),
  agitees: a('Séances agitées', "Interjections et exclamations rapportées au nombre de mots, pour ne pas favoriser les longues séances.", 'Repère les sujets et les moments qui divisent le plus.'),
  exclam: a('Exclamations', "Mentions « Exclamations » ou « Protestations » dans le compte rendu.", 'Réaction collective des bancs, là où une interjection est individuelle.'),
  motsmois: a('Les mots du mois', "Mots nettement plus employés ce mois-ci que dans le reste de la législature.", "Résume l'actualité parlementaire sans parti pris."),
  vocabulaire: a('Vocabulaire caractéristique', 'Mots employés nettement plus que par les autres. Ce ne sont pas les plus fréquents, mais les plus distinctifs.', "Révèle les sujets et le style propres à chacun."),
  applx: a("Applaudissements d'autres groupes", "Applaudissements venus de bancs autres que ceux de son groupe.", 'Bien plus rares, donc plus révélateurs, que ceux de ses alliés.'),
  reactions: a('Réactions en séance', "Applaudissements et interjections relevés au compte rendu, d'un groupe vers l'autre.", 'Montre qui soutient qui et qui s’accroche avec qui, au-delà des votes.'),

  // Influence
  organisations: a('Organisations citées', "Les députés indiquent parfois qu'un amendement a été travaillé avec une organisation. Seules ces mentions sont comptées.", "Éclaire l'influence déclarée. Ceux qui ne citent personne n'apparaissent pas : citer est une marque de transparence."),
  auteurs: a('Auteurs', "Nombre de députés différents ayant cité cette organisation.", "Distingue une influence large d'un seul député très actif."),
  communs: a('Groupes aux textes communs', "Amendements aux exposés presque identiques, déposés dans les deux groupes.", "Signale une source commune ou une coordination."),
  qcopies: a('Questions écrites identiques', "Questions au texte presque identique posées par plusieurs députés.", "Indique souvent un modèle fourni par une organisation. C'est courant et légal."),
  acopies: a('Amendements identiques', "Exposés presque identiques déposés dans au moins trois groupes.", "Montre les textes types qui circulent entre des camps opposés."),
  exemplaires: a('Exemplaires', "Nombre d'amendements repérés dans la série.", 'Plus il est élevé, plus le texte a circulé.'),
  ministeres: a('Délais de réponse', "Temps entre la question écrite et la réponse publiée. Le délai prévu est de deux mois.", 'Mesure le respect du contrôle parlementaire par chaque ministère.'),
  repondues: a('Répondues', 'Part des questions ayant reçu une réponse publiée.', "Les questions récentes n'ont pas forcément eu le temps d'en recevoir une."),
  delai: a('Délai médian', 'La moitié des réponses est arrivée plus vite, la moitié plus tard.', 'Plus fiable que la moyenne, que quelques réponses très tardives fausseraient.'),
  hors: a('Hors délai', "Part des réponses arrivées après plus de deux mois, parmi les questions répondues.", "Montre si le retard est l'exception ou la règle."),
  enattente: a('En attente', "Questions sans réponse à ce jour.", 'À lire avec la plus vieille attente, qui montre les oublis.'),

  // Intérêts
  participations: aide('parts'),
  revenus: aide('rev'),
  lignes: a('Lignes', 'Nombre de participations financières déclarées.', 'Distingue un placement unique d’un portefeuille varié.'),
  mandats: a('Mandats électifs', "Mandats locaux ou autres déclarés à la HATVP, y compris terminés récemment.", "Montre l'ancrage local et le cumul dans le temps."),
  dirigeantes: a('Fonctions dirigeantes', "Direction ou administration d'entreprises, d'associations ou d'organismes, y compris passées.", "Repère les liens avec des secteurs sur lesquels il ou elle peut voter."),
  benevolat: a('Bénévolat', "Fonctions bénévoles déclarées car susceptibles de créer un conflit d'intérêts.", 'Un engagement non payé peut aussi influencer.'),
  cotees: a('Sociétés cotées', "Participations reconnues dans une liste de grandes entreprises cotées en Bourse.", 'Facilite le rapprochement avec les textes qui les concernent.'),
  deports: a('Déports', "Textes sur lesquels il ou elle a déclaré ne pas vouloir intervenir, en raison d'un intérêt personnel.", "C'est une bonne pratique de prévention des conflits d'intérêts."),

  // Textes
  amdtexte: a('Amendements', "Amendements déposés sur ce texte, en commission et en séance.", "Indique les textes les plus disputés, ou les plus obstrués."),
  adoptes: a('Adoptés', "Nombre d'amendements adoptés et, entre parenthèses, leur part parmi les adoptés et rejetés.", "Montre si le débat a vraiment modifié le texte."),
  scrutins: a('Scrutins', 'Votes nominatifs tenus sur ce texte.', "Plus il y en a, plus les groupes ont voulu afficher leurs positions."),
  amende: a('Qui a amendé', "Part de chaque groupe dans les amendements déposés.", "Révèle quels groupes se sont investis, ou ont fait obstruction."),

  // Projections
  simulateur: a('Simulateur de majorité', "Rejoue le vote un grand nombre de fois, avec les positions choisies et la présence observée dans de vrais scrutins.", "Montre quelles alliances suffisent et combien l'absence pèse. Ce n'est pas une prévision."),
  aveugle: a("Fiabilité à l'aveugle", "Le modèle n'apprend que sur les mois passés, puis on compare ses réponses aux votes suivants.", "Dit honnêtement à quel point s'y fier, face à une réponse toute faite."),
  previsibilite: a('Prévisibilité', "Part des positions du groupe bien anticipées d'après ses habitudes.", "Un groupe prévisible a une ligne stable. Un groupe imprévisible peut faire basculer un vote."),
  confiance: a('Confiance annoncée', "Quand le modèle se dit sûr à 80 %, il devrait avoir raison environ 8 fois sur 10.", 'Vérifie que le modèle sait reconnaître ses propres doutes.'),

  // Budget
  depublique: a('Dépenses publiques', "Tout ce que dépensent l'État, la Sécurité sociale et les collectivités, sans compter deux fois ce qu'ils se versent entre eux.", "L'État seul n'en gère qu'une partie : regarder son budget ne suffit pas."),
  recpublique: a('Recettes publiques', "Impôts, cotisations, ventes et autres revenus des administrations. L'emprunt n'est pas une recette.", "Comparées aux dépenses, elles disent si le pays vit à crédit."),
  deficit: a('Déficit', "Dépenses moins recettes sur l'année. Il est couvert par l'emprunt.", "Chaque déficit s'ajoute à la dette et aux intérêts des années suivantes."),
  dette: a('Dette publique', "Total emprunté par les administrations et non encore remboursé, en fin d'année.", "À ne pas confondre avec le déficit, qui ne porte que sur un an."),
  unite: a('Unité', "Le même montant, rapporté à des repères différents. Passez sur chaque choix pour savoir à quoi il sert.", "Un milliard ne dit pas grand-chose seul. Un pourcentage ou un montant par habitant le rend comparable."),
  fluxbudget: a('Du prélèvement à la dépense', "À gauche, qui paie. Au centre, la caisse qui encaisse et dépense. À droite, l'usage. L'épaisseur suit le montant.", "Montre qu'un même impôt peut alimenter plusieurs caisses, et que les caisses se financent entre elles."),
  prorata: a('Calcul au prorata', "Sauf exception, un impôt n'est pas réservé à une dépense. Chaque recette est donc répartie comme les dépenses de la caisse qui la reçoit, versements entre caisses compris.", "Donne un ordre de grandeur honnête de « à quoi sert mon impôt ». Ce n'est pas un suivi comptable."),
  caisse: a('Qui dépense', "La caisse qui paie le destinataire final. Une aide de l'État à une commune est comptée là où la commune la dépense.", "Dit à qui demander des comptes."),
  naturedep: a('Sous quelle forme', "Nature de la dépense : argent versé aux ménages, salaires, achats, investissement, etc.", "Deux politiques de même coût peuvent consister à verser des aides ou à employer des agents."),
  comparaison: a('Ailleurs en Europe', "Même dépense dans d'autres pays, en part du PIB, selon la même nomenclature.", "Un écart peut venir de l'organisation : une retraite privée n'apparaît pas dans les dépenses publiques."),
  evolbudget: a('Évolution', "Le même poste, année par année, dans l'unité choisie.", "En part du PIB, une hausse peut aussi venir d'un PIB qui recule, comme en 2009 ou en 2020."),
  creditsetat: a("Budget de l'État", "Crédits par mission, programme et action : exécutés en 2024, votés pour 2025, demandés pour 2026 dans le projet de loi de finances.", "C'est ce que les députés votent chaque automne."),
  niches: a('Niches fiscales', "Réductions et exonérations d'impôt. L'État renonce à une recette au lieu de verser une aide.", "Elles n'apparaissent pas dans les crédits votés, alors qu'elles coûtent autant qu'une dépense."),
  pointspib: a('Points de PIB', "Différence entre deux pourcentages du PIB. De 10 % à 12 %, la hausse est de 2 points.", "Montre ce qui a pris ou perdu du poids, sans l'effet de l'inflation."),
}
export const SORT = { 'adopté': 'adopte', 'rejeté': 'rejete', 'tombé': 'tombe', 'retiré': 'retire', 'non soutenu': 'nonsoutenu', irrecevable: 'irrecevable', 'en attente': 'attente' }
// Libellé d'un sort d'amendement, au singulier ou au pluriel → sa définition.
export const sort = (k) => A[SORT[(k ?? '').toLowerCase().replace(/s$/, '').replace('soutenus', 'soutenu')]] ?? null
// a : clé du glossaire ; k : clé d'indicateur.
export const contenu = ({ a: g, k, c }) => { const x = c ?? (k ? aide(k) : A[g]); if (!x) throw new Error(`aide inconnue : ${g ?? k}`); return x }
