TRUNCATE TABLE "user", "item", "planet", "character", "favorite" RESTART IDENTITY CASCADE;

INSERT INTO "user" (firstname, lastname, email, password, is_active) 
VALUES 
('jose', 'rey', 'jose@example.com', '1234abc', false),
('mary', 'smith', 'mary@example.com', 'abcd1234', false),
('bob', 'johnson', 'bob@example.com', 's1234', false),
('jake', 'lopez', 'jake@example.com', '222kkk', true), 
('carlos', 'garcia', 'carlos@example.com', '1112sdj', false);

INSERT INTO "item" (category) 
VALUES 
('planet'),
('planet'),
('planet'),
('character'),
('character'),
('character');

INSERT INTO "planet" (item_id, name, size, gravity) 
VALUES 
(1, 'tatooine', 12000, 1),
(2, 'yavin IV', 13000, 2),
(3, 'hoth', 14000, 3);

INSERT INTO "character" (item_id, name, height, weight) 
VALUES 
(4, 'Luke Skywalker', 176, 78),
(5, 'Darth Vader', 202, 136),
(6, 'Leia Organa', 150, 49);

INSERT INTO "favorite" (name)
VALUES 
('tatooine'),
('Luke Skywalker'),
('Leia Organa');

INSERT INTO "users_favs" (user_id, fav_id)
VALUES
(1, 1),
(1, 2),
(4, 1),
(4, 2),
(4, 3),
(5, 3);

INSERT INTO "items_favs" (item_id, fav_id)
VALUES
(1, 1),
(4, 2),
(6, 3);