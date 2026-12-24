DROP TABLE IF EXISTS raw_messages, desk_choice CASCADE;
CREATE TABLE raw_messages (
  id         integer PRIMARY KEY,
  channel    text NOT NULL,
  day        integer NOT NULL,
  order_text text,              -- as the customer or the channel wrote it
  body       text NOT NULL,
  product    text,
  size       text
);
CREATE TABLE desk_choice (
  id     integer PRIMARY KEY REFERENCES raw_messages (id),
  desk   text NOT NULL,
  sure   real NOT NULL,
  person boolean NOT NULL       -- true if a person had to choose
);
