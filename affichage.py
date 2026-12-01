from typing import Callable, List
from rich.panel import Panel
from rich.text import Text
from rich.live import Live
from rich.console import Console
import readchar


SPECIAL_KEYS = {
    readchar.key.UP: "UP",
    readchar.key.DOWN: "DOWN",
    readchar.key.LEFT: "LEFT",
    readchar.key.RIGHT: "RIGHT",
    readchar.key.ENTER: "ENTER",
    readchar.key.BACKSPACE: "BACKSPACE",
    readchar.key.TAB: "TAB",
    readchar.key.ESC: "ESC",
    readchar.key.SPACE: "SPACE",
    readchar.key.DELETE: "DELETE",
}


def format_key(k: str) -> str:
    if k in SPECIAL_KEYS:
        return SPECIAL_KEYS[k]
    if k.isprintable():
        return k
    # Fallback for unmapped control keys (e.g., Ctrl+C -> '\x03')
    return repr(k)


CANCEL_KEYS = (readchar.key.CTRL_C, readchar.key.ESC,
               "\x1b", "\x1b\x1b", "\x03", "\x1b\x03")


class Affichage:

	console = Console()

	@classmethod
	def display_vue(cls, vue: Callable, max_index=1):
		if max_index <= 0:
			max_index = 1
		index_actuel = 0
		with Live(vue(index_actuel), console=cls.console, refresh_per_second=20, transient=True) as live:
			while True:
				touche = readchar.readkey()
				if touche == readchar.key.UP:
					index_actuel = (index_actuel - 1) % max_index
					live.update(vue(index_actuel))
				elif touche == readchar.key.DOWN:
					index_actuel = (index_actuel + 1) % max_index
					live.update(vue(index_actuel))
				elif touche == readchar.key.ENTER:
					return index_actuel
				elif touche in CANCEL_KEYS:
					return None

	@classmethod
	def demander_input(cls, prompt: str) -> str:
		return cls.console.input(prompt)

	BOX_HEIGHT = 20

	@classmethod
	def show_error(cls, error: str):
		texte = Text(error, style="bold red")
		return Panel(
			texte,
			title="[bold]Erreur[/bold]",
			border_style="red",
			height=cls.BOX_HEIGHT,
			expand=True,
			padding=(1, 2),
		)

	@classmethod
	def create_info_box(cls, titre: str, info: str, box_color: str, text_color: str) -> Panel:
		texte = Text(info, justify="center", style=text_color)
		return Panel(
			texte,
			title=f"[bold {box_color}]✦ {titre} ✦[/]",
			title_align="center",
			border_style=box_color,
			height=cls.BOX_HEIGHT,
			expand=True,
			padding=(1, 2),
		)

	@classmethod
	def create_select_box(cls, titre: str, items: List, index: int, box_color: str, text_color: str, hover_color: str) -> Panel:
		texte = Text(justify="center")
		dernier = len(items) - 1
		for i, item in enumerate(items):
			fin = "\n" if i < dernier else ""
			if i == index:
				texte.append(f" ❯ {item} ❮ ", style=f"bold {hover_color} reverse")
			else:
				texte.append(f"   {item}   ", style=text_color)
			texte.append(fin)

		return Panel(
			texte,
			title=f"[bold {box_color}]✦ {titre} ✦[/]",
			title_align="center",
			subtitle="[dim]↑/↓ naviguer • ⏎ valider[/dim]",
			subtitle_align="center",
			border_style=box_color,
			height=cls.BOX_HEIGHT,
			expand=True,
			padding=(1, 2),
		)from typing import List
from rich.panel import Panel
from rich.columns import Columns
from rich.layout import Layout
from typing import Callable
from affichage import Affichage
from game_classes import Character, Enemy, Item
from model import SaveDB, ScoreDB
OPTIONS_TOUR = ["Attaquer", "Utiliser un objet", "Passer"]
OPTIONS_ECRAN_TITRE = ["Nouvelle Partie",
                       "Charger Partie", "Leaderboard", "Quitter"]
OPTIONS_GAME_OVER = ["Retour à l'écran titre", "Quitter"]


def create_columns(cols) -> Layout:
	layout = Layout()

	# Ratios selon le nombre de colonnes (1, 2 ou 3)
	ratios = {1: [1], 2: [1, 1], 3: [2, 3, 2]}[len(cols)]

	layout.split_row(
		*[Layout(name=f"col{i}", ratio=r) for i, r in enumerate(ratios)]
	)
	# Assigner les colonnes aux différentes sections
	for i, col in enumerate(cols):
		layout[f"col{i}"].update(col)

	return layout


def details_objet(objet: Item) -> str:
	lignes = [
		objet.name,
		objet.description,
		f"Type : {objet.item_type}",
		f"Rareté : {objet.rarity}",
	]
	for stat, valeur in objet.stats.items():
		lignes.append(f"{stat} : {valeur:+d}")
	return "\n".join(lignes)


def details_sauvegarde(sauvegarde: SaveDB) -> str:
	lignes = [f"Joueur : {sauvegarde.player_name}", f"Score : {sauvegarde.score}"]
	lignes += ["", "Équipe"]
	lignes += [f"{perso.name} - PV {perso.hp}" for perso in sauvegarde.equipe]
	lignes += ["", "Monstres"]
	lignes += [f"{monstre.name} - PV {monstre.hp}" for monstre in sauvegarde.monsters]
	lignes += ["", "Inventaire"]
	lignes += [objet.name for objet in sauvegarde.inventaire] or ["Vide"]
	return "\n".join(lignes)


def VueInventaire(inventaire: List[Item], team: List[Character]) -> Callable:
	def create_details_info(index: int) -> str:
		if not inventaire:
			return "Inventaire vide"
		return details_objet(inventaire[index])

	def inner_VueInventaire(index: int):
		selected_box = Affichage.create_select_box(
			titre="Inventaire",
			items=inventaire,
			index=index,
			box_color="blue",
			text_color="white",
			hover_color="yellow"
		)

		details = Affichage.create_info_box(
			titre="Détails",
			info=create_details_info(index),
			box_color="magenta",
			text_color="white"

		)
		Team = Affichage.create_info_box(
			titre="Équipe",
			info="\n".join(str(member) for member in team),
			box_color="green",
			text_color="white"
		)

		return create_columns([
			selected_box,
			details,
			Team
		])

	return inner_VueInventaire


def VueSelectionCibleObjet(objet: Item, team: List[Character]) -> Callable:
	def inner_VueSelectionCibleObjet(index: int):

		selected_box = Affichage.create_select_box(
			titre=f"Choisir une cible pour {objet}",
			items=team,
			index=index,
			box_color="blue",
			text_color="white",
			hover_color="yellow"
		)
		details = Affichage.create_info_box(
			titre="Détails de l'objet",
			info=details_objet(objet),
			box_color="magenta",
			text_color="white"
		)

		return create_columns([
			selected_box,
			details
		])

	return inner_VueSelectionCibleObjet


def VueTourJoueur(team: List[Character], perso: Character, ennemis: List[Enemy]) -> Callable:

	def inner_VueTourJoueur(index: int):
		selected_box = Affichage.create_info_box(
			titre=f"Tour du personnage : {perso.name}",
			info="\n".join(str(member) for member in team),
			box_color="blue",
			text_color="white",
		)

		details = Affichage.create_select_box(
			titre="Choix d'action",
			items=OPTIONS_TOUR,
			index=index,
			box_color="magenta",
			text_color="white",
			hover_color="yellow"
		)

		ennemis_box = Affichage.create_info_box(
			titre="Ennemis",
			info="\n".join(str(enemy) for enemy in ennemis),
			box_color="red",
			text_color="white"
		)

		return create_columns([
			selected_box,
			details,
			ennemis_box
		])

	return inner_VueTourJoueur


def VueChoixCible(team: List[Character], perso: Character, ennemis: List[Enemy]) -> Callable:
	def inner_VueChoixCible(index: int):

		PersoBox = Affichage.create_info_box(
			titre="Personnage Attaquant",
			info=str(perso),
			box_color="magenta",
			text_color="white"
		)

		selected_box = Affichage.create_select_box(
			titre=f"Choisir une cible pour {perso.name}",
			items=ennemis,
			index=index,
			box_color="blue",
			text_color="white",
			hover_color="yellow"
		)

		details = Affichage.create_info_box(
			titre="Projection des degats pour la cible",
			info=str(perso.ProjectDamage(ennemis[index])),
			box_color="magenta",
			text_color="white"
		)

		return create_columns([
			PersoBox,
			details,
			selected_box
		])

	return inner_VueChoixCible


def VueInfoTour(team: List[Character], event: str, ennemis: List[Enemy]) -> Callable:
    def inner_VueInfoTour(index: int):
        team_box = Affichage.create_info_box(
            titre="Équipe",
            info="\n".join(str(member) for member in team),
            box_color="blue",
            text_color="white"
        )

        event_box = Affichage.create_info_box(
            titre="Événement",
            info=event,
            box_color="magenta",
            text_color="white"
        )

        ennemis_box = Affichage.create_info_box(
            titre="Ennemis",
            info="\n".join(str(enemy) for enemy in ennemis),
            box_color="red",
            text_color="white"
        )

        return create_columns([
            team_box,
            event_box,
            ennemis_box
        ])

    return inner_VueInfoTour


def VueSelectionEquipe(team: List[Character], listSelection: List[Character]) -> Callable:
    def inner_VueSelectionEquipe(index: int):
        team_box = Affichage.create_info_box(
            titre="Équipe",
            info="\n".join(str(member) for member in team),
            box_color="blue",
            text_color="white"
        )

        selection_box = Affichage.create_select_box(
            titre="Sélection de l'équipe",
            items=listSelection,
            index=index,
            box_color="magenta",
            text_color="white",
            hover_color="yellow"
        )

        return create_columns([
            team_box,
            selection_box
        ])

    return inner_VueSelectionEquipe


def VueEcranTitre() -> Callable:

	def inner_VueEcranTitre(index: int):
		return Affichage.create_select_box(
			titre="Écran Titre",
			items=OPTIONS_ECRAN_TITRE,
			index=index,
			box_color="cyan",
			text_color="white",
			hover_color="yellow"
		)

	return inner_VueEcranTitre


def VueLeaderboard(scores: List[ScoreDB]) -> Callable:
	def inner_VueLeaderboard(index: int):
		if scores:
			info = "\n".join(
				f"{rang}. {score.player_name} - {score.score}"
				for rang, score in enumerate(scores, start=1)
			)
		else:
			info = "Aucun score enregistré"

		return Affichage.create_info_box(
			titre="Leaderboard",
			info=info,
			box_color="yellow",
			text_color="white"
		)

	return inner_VueLeaderboard


def VueGameOver() -> Callable:

	def inner_VueGameOver(index: int):
		return Affichage.create_select_box(
			titre="Game Over",
			items=OPTIONS_GAME_OVER,
			index=index,
			box_color="red",
			text_color="white",
			hover_color="yellow"
		)

	return inner_VueGameOver


def VueChargerSauvegarde(sauvegardes: List[SaveDB]) -> Callable:
	def create_details_info(index: int) -> str:
		if not sauvegardes:
			return "Aucune sauvegarde disponible"
		return details_sauvegarde(sauvegardes[index])

	def inner_VueChargerSauvegarde(index: int):
		selected_box = Affichage.create_select_box(
			titre="Charger une sauvegarde",
			items=[f"{save.player_name} - {save.score}" for save in sauvegardes],
			index=index,
			box_color="blue",
			text_color="white",
			hover_color="yellow"
		)

		details = Affichage.create_info_box(
			titre="Détails",
			info=create_details_info(index),
			box_color="magenta",
			text_color="white"
		)

		return create_columns([
			selected_box,
			details
		])

	return inner_VueChargerSauvegarde


def VueQuitter() -> Callable:
	def inner_VueQuitter(index: int) -> Panel:
		return Panel("Quitter le jeu")

	return inner_VueQuitter