erDiagram
	monsters_drop ||--|| monsters : references
	monsters_drop }o--|| items : references
	items }o--|| droprate : references
	items ||--|| item_effects : references
	items ||--|| item_effects : references
	monsters ||--o{ wave_monsters : references
	waves ||--|| wave_monsters : references
	waves }o--|| difficulté : references
	inventaire }o--|| items : references
	sauvegardes ||--o{ save_characters : references
	sauvegardes ||--o{ save_inventory : references
	save_monsters }o--|| sauvegardes : references
	monsters ||--o{ save_monsters : references
	save_characters }o--|| characters : references
	save_equipment }o--|| save_characters : references
	save_equipment }o--|| items : references

	characters {
		INTEGER id
		VARCHAR(255) name
		INTEGER atk
		INTEGER def
		INTEGER hp
	}

	monsters {
		INTEGER id
		VARCHAR(255) name
		INTEGER atk
		INTEGER def
		INTEGER hp
	}

	waves {
		INTEGER id
		INTEGER wave_number
		INTEGER lap
	}

	monsters_drop {
		INTEGER monsters_drop_ID
		INTEGER monster_ID
		INTEGER item_ID
	}

	items {
		INTEGER id
		VARCHAR(255) name
		VARCHAR(255) item_type
		VARCHAR(255) rarity
		VARCHAR(255) effect
		BOOLEAN consumable
	}

	sauvegardes {
		INTEGER id
		VARCHAR(255) player_name
		INTEGER score
		INTEGER vague_actuelle
	}

	droprate {
		VARCHAR(255) rarity
		NUMERIC droprate
	}

	item_effects {
		INTEGER item_id
		VARCHAR(255) effect
		INTEGER valeur
	}

	difficulté {
		INTEGER lap
		NUMERIC health multiplier
		NUMERIC attack multiplier
		NUMERIC defense multiplier
		NUMERIC drop multiplier
	}

	wave_monsters {
		INTEGER wave_id
		INTEGER monster_id
	}

	score {
		INTEGER id
		VARCHAR(255) player_name
		INTEGER score
	}

	inventaire {
		INTEGER id
		INTEGER save_id
		INTEGER item_id
	}

	save_characters {
		INTEGER id
		INTEGER save_ID
		INTEGER character_ID
		INTEGER hp
	}

	save_equipment {
		INTEGER id
		INTEGER save_character_ID
		INTEGER item_ID
	}

	save_inventory {
		INTEGER id
		INTEGER save_ID
		INTEGER item_ID
	}

	save_monsters {
		INTEGER id
		INTEGER save_ID
		INTEGER monster_ID
		INTEGER hp
	}