-- =============================================================================
-- Schema en etoile BOUCHON + donnees factices.
-- Sert a la Personne 3 (text-to-SQL) pour developper SANS attendre P1/P2.
-- A remplacer par le vrai Gold produit par P2 le moment venu.
--
-- Usage : psql "postgresql://app:app12345@localhost:5432/gold" -f seed_bouchon.sql
-- =============================================================================

DROP TABLE IF EXISTS fait_but, fait_match, dim_joueur, dim_equipe, dim_edition CASCADE;

CREATE TABLE dim_edition (
    id_edition INT PRIMARY KEY,
    annee      INT NOT NULL,
    pays_hote  TEXT NOT NULL
);

CREATE TABLE dim_equipe (
    id_equipe     INT PRIMARY KEY,
    pays          TEXT NOT NULL,
    confederation TEXT
);

CREATE TABLE dim_joueur (
    id_joueur INT PRIMARY KEY,
    nom       TEXT NOT NULL,
    poste     TEXT
);

CREATE TABLE fait_match (
    id_match      INT PRIMARY KEY,
    id_edition    INT REFERENCES dim_edition(id_edition),
    id_equipe_dom INT REFERENCES dim_equipe(id_equipe),
    id_equipe_ext INT REFERENCES dim_equipe(id_equipe),
    score_dom     INT,
    score_ext     INT,
    phase         TEXT
);

CREATE TABLE fait_but (
    id_but    INT PRIMARY KEY,
    id_match  INT REFERENCES fait_match(id_match),
    id_joueur INT REFERENCES dim_joueur(id_joueur),
    minute    INT,
    periode   TEXT
);

INSERT INTO dim_edition VALUES
    (1, 1998, 'France'),
    (2, 2014, 'Bresil'),
    (3, 2018, 'Russie');

INSERT INTO dim_equipe VALUES
    (1, 'France',    'UEFA'),
    (2, 'Bresil',    'CONMEBOL'),
    (3, 'Croatie',   'UEFA'),
    (4, 'Allemagne', 'UEFA');

INSERT INTO dim_joueur VALUES
    (1, 'Zinedine Zidane', 'Milieu'),
    (2, 'Kylian Mbappe',   'Attaquant'),
    (3, 'Antoine Griezmann','Attaquant'),
    (4, 'Neymar',          'Attaquant');

INSERT INTO fait_match VALUES
    (1, 1, 1, 2, 3, 0, 'Finale'),   -- 1998 France-Bresil
    (2, 3, 1, 3, 4, 2, 'Finale'),   -- 2018 France-Croatie
    (3, 2, 2, 4, 1, 7, 'Demi');     -- 2014 Bresil-Allemagne

INSERT INTO fait_but VALUES
    (1, 1, 1, 27,  '1ere'),
    (2, 1, 1, 45,  '1ere'),
    (3, 2, 2, 65,  '2eme'),
    (4, 2, 3, 38,  '1ere'),
    (5, 2, 2, 90,  '2eme'),
    (6, 3, 4, 50,  '2eme');
