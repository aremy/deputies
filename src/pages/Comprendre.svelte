<script>
  import { app, G, load, scrutins } from '../lib/store.svelte.js'
  import { int, pc } from '../lib/fmt.js'
  import { def } from '../lib/classements.js'
  const m = app.meta
  let sc = $state(null), infl = $state(null)
  scrutins().then((x) => (sc = x.list)); load('influence').then((x) => (infl = x))
  let am = $derived(sc && (100 * sc.filter((s) => /amendement/.test(s.k)).length) / sc.length)
  let so = $derived(infl && Object.fromEntries(Object.entries(infl.sorts).map(([k, v]) => [k, (100 * v) / infl.nam])))
  const plus = m.groupes.filter((g) => g[0] !== 'NI').reduce((a, g) => (g[3] > a[3] ? g : a))
  const PLAN = [['roles', 'Les trois rôles'], ['semaine', 'Une semaine type'], ['commission', 'La commission'], ['seance', 'La séance'], ['votes', 'Les votes'], ['amendements', 'Les amendements'], ['groupes', 'Les groupes'], ['controle', 'Le contrôle du Gouvernement'], ['limites', 'Ce qu’on ne voit pas']]
  const JOURS = [['Lundi', [['c', 'Circonscription'], ['c', 'Circonscription, parfois séance'], ['s', 'Parfois séance']]], ['Mardi', [['gp', 'Réunion de groupe'], ['s', 'Questions au Gouvernement, séance'], ['s', 'Séance']]], ['Mercredi', [['k', 'Commission'], ['s', 'Questions au Gouvernement, séance'], ['s', 'Séance']]], ['Jeudi', [['s', 'Séance'], ['s', 'Séance'], ['s', 'Séance']]], ['Vendredi', [['c', 'Circonscription, parfois séance'], ['c', 'Circonscription'], ['v', '']]]]
  const ETAPES = [['Dépôt', 'Un projet vient du Gouvernement, une proposition vient d’un parlementaire.'], ['Commission', 'Un petit groupe spécialisé étudie, auditionne et réécrit le texte.'], ['Séance', 'Tous les députés peuvent débattre, amender, puis voter l’ensemble.'], ['Sénat et navette', 'Le texte fait l’aller-retour. En cas de désaccord, l’Assemblée peut avoir le dernier mot.'], ['Promulgation', 'Après un éventuel contrôle du Conseil constitutionnel, la loi est publiée.']]
  const aller = (id, doux = true) => document.getElementById('s-' + id)?.scrollIntoView({ behavior: doux && !matchMedia('(prefers-reduced-motion: reduce)').matches ? 'smooth' : 'auto', block: 'start' })
  $effect(() => { const s = app.route.q.s; if (s) requestAnimationFrame(() => aller(s, false)) })
</script>
{#snippet stats(l, texte)}<aside class="panel"><h3>Dans les chiffres</h3><p>{texte}</p>{#if l.length}<p class="li">{#each l as k}<a href="#/palmares/{k}">{def(k).s}</a>{/each}</p>{/if}</aside>{/snippet}

<div class="head"><h1>Comprendre l'Assemblée</h1><p class="lead">Ce que fait un député de ses semaines, et ce que cela change pour lire les classements. Cinq minutes, sans jargon.</p></div>
<nav class="pl" aria-label="Sommaire">{#each PLAN as [k, t]}<button onclick={() => aller(k)}>{t}</button>{/each}</nav>

<section id="s-roles"><div><h2>Les trois rôles d'un député</h2>
  <p>Les 577 députés <b>votent la loi</b>, <b>contrôlent le Gouvernement</b> et <b>représentent les citoyens</b>, à Paris comme dans leur circonscription.</p>
  <p>Une loi suit à peu près ce parcours :</p>
  <ol class="et">{#each ETAPES as [t, d]}<li><b>{t}</b><span>{d}</span></li>{/each}</ol></div>
  {@render stats([], 'Ce site mesure surtout les deux premiers rôles, car ils laissent des traces publiques : votes, présences, discours, amendements, questions. Le travail en circonscription n’en laisse presque pas.')}</section>

<section id="s-semaine"><div><h2>Une semaine type</h2>
  <p>L'essentiel se concentre du mardi au jeudi. Beaucoup de choses ont lieu en même temps : on ne peut pas être en commission et dans l'hémicycle.</p>
  <div class="scroll"><table class="sem"><thead><tr><th></th>{#each JOURS as [j]}<th>{j}</th>{/each}</tr></thead><tbody>{#each ['Matin', 'Après-midi', 'Soir'] as h, i}<tr><th>{h}</th>{#each JOURS as [, l]}<td class={l[i][0]}>{l[i][1]}</td>{/each}</tr>{/each}</tbody></table></div>
  <p class="note">Exemple simplifié. Le calendrier change selon les textes : pendant le budget, on siège aussi certains week-ends.</p></div>
  {@render stats(['jours', 'part'], 'Être absent d’un vote ne veut pas dire ne pas travailler. C’est pourquoi « Jours actifs » compte toute trace de présence : un vote en personne, une prise de parole ou une commission.')}</section>

<section id="s-commission"><div><h2>La commission, l'atelier de la loi</h2>
  <p>Chaque député peut appartenir à l'une des <b>huit commissions permanentes</b> : finances, lois, affaires sociales, défense, etc. Elles comptent environ 70 membres chacune.</p>
  <p>C'est là que le texte est étudié ligne à ligne. La commission auditionne des experts et des ministres, désigne un <b>rapporteur</b> qui suit le texte, et vote de premiers amendements. Sauf exceptions, comme le budget, c'est <b>sa version</b> qui arrive ensuite dans l'hémicycle.</p></div>
  {@render stats(['com'], `Le député médian est pointé présent à ${pc(m.med.com)} des réunions. Les absences excusées comptent comme des absences, et une réunion peut tomber en même temps qu’une séance. Un député discret dans l’hémicycle peut être très actif ici.`)}</section>

<section id="s-seance"><div><h2>La séance, dans l'hémicycle</h2>
  <p>C'est la partie filmée. Les groupes exposent leur position, puis on examine les articles et les amendements un par un, souvent jusqu'à minuit.</p>
  <p>Les députés ne sont pas tous là : chaque groupe envoie surtout ceux qui <b>suivent le texte</b> et organise des permanences. Un compte rendu intégral note tout ce qui est dit, y compris les applaudissements et les remarques lancées sans micro.</p></div>
  {@render stats(['mots', 'inter', 'appl', 'host'], 'Parler beaucoup dépend du rôle : un rapporteur ou un orateur de groupe intervient bien plus qu’un autre. Ces chiffres décrivent un style et une fonction, pas une valeur.')}</section>

<section id="s-votes"><div><h2>Les votes</h2>
  <dl><dt>À main levée</dt><dd>Le cas ordinaire. Rapide, et sans trace de qui a voté quoi : ces votes sont absents du site.</dd>
    <dt>Scrutin public</dt><dd>Le vote de chacun est enregistré et publié, souvent à la demande d'un groupe. C'est la base de nos chiffres : {int(m.scrutins)} scrutins{#if am}, dont {pc(am)} sur de simples amendements{/if}.</dd>
    <dt>Votes importants</dt><dd>Les scrutins solennels, annoncés à l'avance, et les votes sur l'ensemble d'un texte. C'est là que l'absence se remarque.</dd>
    <dt>Délégation</dt><dd>Un député empêché peut confier son vote à un collègue. Chacun ne peut porter qu'une seule délégation.</dd></dl></div>
  {@render stats(['part', 'sol', 'deleg'], `Voilà pourquoi la participation moyenne n’est que de ${pc(m.part)} : la plupart des votes portent sur des détails, tranchés par les présents. Sur les votes importants, elle monte à ${pc(m.partsol)}.`)}</section>

<section id="s-amendements"><div><h2>Les amendements</h2>
  <p>Un amendement propose de <b>modifier un texte</b> : ajouter, changer ou supprimer un passage. C'est l'outil principal d'un député.</p>
  <p>Beaucoup ne sont jamais votés. Certains sont <b>irrecevables</b>, parce qu'ils créent une dépense ou s'éloignent du sujet. D'autres sont <b>retirés</b> après discussion, <b>tombent</b> parce qu'un vote précédent les a rendus inutiles, ou ne sont <b>pas soutenus</b> faute de quelqu'un pour les défendre.</p></div>
  {@render stats(['amd', 'amdok', 'amdtx', 'nonsoutp'], so ? `Sur ${int(infl.nam)} amendements, ${pc(so.adopte)} ont été adoptés, ${pc(so.rejete)} rejetés et ${pc(so.irrecevable)} jugés irrecevables. En déposer des centaines peut servir à améliorer un texte, ou à ralentir son examen : le nombre seul ne dit pas lequel.` : 'Le nombre seul ne dit pas si l’on améliore un texte ou si l’on ralentit son examen.')}</section>

<section id="s-groupes"><div><h2>Les groupes politiques</h2>
  <p>Les députés se rassemblent par affinité, à partir de <b>15 membres</b>. Le groupe répartit le temps de parole, choisit qui suit quel texte et donne une consigne de vote. Rien n'oblige à la suivre, mais s'en écarter souvent a un coût politique.</p>
  <p>La majorité absolue est de 289 sièges. Aucun groupe ne l'atteint : le plus grand, {G[plus[0]].n}, en compte {plus[3]}. Chaque texte se joue donc sur des alliances. Les députés sans groupe sont les <b>non-inscrits</b>.</p></div>
  {@render stats(['loy', 'gagne', 'cosign'], 'Une loyauté élevée est la norme, d’où des écarts très serrés en haut du classement. Et se trouver du côté des gagnants dépend surtout du groupe, pas du talent.')}</section>

<section id="s-controle"><div><h2>Le contrôle du Gouvernement</h2>
  <p>Les <b>questions au Gouvernement</b>, le mardi et le mercredi, sont le moment le plus regardé. Les <b>questions écrites</b> sont bien plus nombreuses : un ministre a deux mois pour répondre, un délai souvent dépassé.</p>
  <p>L'Assemblée peut aussi enquêter, et renverser le Gouvernement par une <b>motion de censure</b> si 289 députés la votent.</p></div>
  {@render stats(['qag', 'qe'], 'Le groupe choisit qui pose les questions en séance. Pour une motion de censure, seuls les votes « pour » sont comptés : ne pas la voter n’est pas une absence.')}</section>

<section id="s-limites"><div><h2>Ce qu'on ne voit pas</h2>
  <ul><li>Les rencontres et permanences en circonscription.</li><li>Les négociations, les auditions menées par un rapporteur et la préparation des textes.</li><li>Les missions, déplacements et réunions de groupe.</li><li>Les congés maladie et maternité, qui ne sont pas publiés.</li></ul></div>
  {@render stats([], 'Un mauvais rang est une question à poser, pas une preuve de paresse. Regardez plusieurs indicateurs ensemble, et comparez à des députés du même groupe.')}
</section>
<p class="lead" style="margin-top:34px"><a href="#/palmares">Voir le palmarès</a> ou <a href="#/methode">lire la méthode de calcul</a>.</p>
<style>
  .pl { display: flex; flex-wrap: wrap; gap: 4px 20px; padding: 10px 0; border-block: 1px solid var(--page-line); } .pl button { border: 0; background: none; padding: 5px 0; color: var(--page-ink2); font-size: .93rem; } .pl button:hover { color: var(--page-ink); text-decoration: underline; }
  section { display: grid; grid-template-columns: minmax(0, 1fr) 340px; gap: 18px 48px; padding-top: 46px; scroll-margin-top: 30px; align-items: start; } section > div { display: grid; gap: 12px; min-width: 0; font-size: 1.02rem; line-height: 1.6; } h2 { font-size: 1.8rem; }
  aside { display: grid; gap: 9px; font-size: .92rem; } .li { display: flex; flex-wrap: wrap; gap: 4px 14px; font-weight: 600; } .note { color: var(--page-ink2); }
  .et { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 14px; } .et li { border-top: 3px solid var(--bar); padding-top: 8px; display: grid; gap: 3px; align-content: start; } .et span { font-size: .85rem; line-height: 1.4; color: var(--page-ink2); }
  .sem { table-layout: fixed; min-width: 620px; border-collapse: separate; border-spacing: 3px; } .sem th { color: var(--page-ink2); border: 0; } .sem th:first-child { width: 78px; } .sem td { border: 0; border-radius: 4px; padding: 9px; font-size: .82rem; line-height: 1.3; height: 54px; vertical-align: top; color: var(--ink); }
  .c { background: #e0e6ee; } .gp { background: #fbe9c4; } .k { background: #cfe6d9; } .s { background: #ccd8ee; }
  dl { margin: 0; display: grid; grid-template-columns: 150px minmax(0, 1fr); gap: 9px 18px; } dt { font-weight: 650; } dd { margin: 0; } ul { margin: 0; padding-left: 20px; display: grid; gap: 5px; }
  @media (max-width: 900px) { section { grid-template-columns: minmax(0, 1fr); padding-top: 34px; } .et { grid-template-columns: minmax(0, 1fr); gap: 10px; } }
  @media (max-width: 560px) { dl { grid-template-columns: minmax(0, 1fr); gap: 2px; } dd { margin-bottom: 8px; } }
</style>
