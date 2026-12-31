-- PostgreSQL. Retrouver vite les commandes d'un client.
create index commandes_client on commandes (client_id);
alter table commandes add column note text not null;
