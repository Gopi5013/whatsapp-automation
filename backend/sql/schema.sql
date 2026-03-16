-- PostgreSQL schema (matches SQLAlchemy models)

create table if not exists customers (
  id serial primary key,
  phone varchar(32) not null unique,
  name varchar(120),
  created_at timestamptz not null default now()
);

create table if not exists admins (
  id serial primary key,
  phone varchar(32) not null unique,
  password_hash varchar(255) not null,
  name varchar(120),
  created_at timestamptz not null default now()
);

create table if not exists drivers (
  id serial primary key,
  name varchar(120) not null,
  phone varchar(32) not null unique,
  password_hash varchar(255) not null,
  is_online boolean not null default false,
  is_available boolean not null default true,
  current_lat double precision,
  current_lng double precision,
  vehicle_number varchar(64),
  created_at timestamptz not null default now()
);

create table if not exists bookings (
  id serial primary key,
  customer_id int not null references customers(id),
  driver_id int references drivers(id),
  pickup_text varchar(255) not null,
  drop_text varchar(255) not null,
  pickup_lat double precision,
  pickup_lng double precision,
  drop_lat double precision,
  drop_lng double precision,
  pickup_time timestamptz not null,
  distance_km double precision,
  eta_min double precision,
  fare_estimated double precision,
  fare_final double precision,
  status varchar(32) not null default 'pending',
  created_at timestamptz not null default now()
);
create index if not exists ix_bookings_customer_id on bookings(customer_id);
create index if not exists ix_bookings_driver_id on bookings(driver_id);
create index if not exists ix_bookings_status on bookings(status);

create table if not exists payments (
  id serial primary key,
  booking_id int not null unique references bookings(id),
  method varchar(32) not null default 'cash',
  status varchar(32) not null default 'unpaid',
  amount double precision not null default 0,
  currency varchar(8) not null default 'INR',
  created_at timestamptz not null default now()
);

create table if not exists ride_history (
  id serial primary key,
  booking_id int not null unique references bookings(id),
  driver_id int not null references drivers(id),
  customer_id int not null references customers(id),
  start_time timestamptz,
  end_time timestamptz,
  distance_km double precision,
  fare_final double precision,
  status varchar(32) not null default 'created',
  created_at timestamptz not null default now()
);

create table if not exists conversation_states (
  id serial primary key,
  customer_phone varchar(32) not null unique,
  state varchar(64) not null default 'idle',
  data jsonb not null default '{}'::jsonb,
  updated_at timestamptz not null default now()
);
create index if not exists ix_conversation_states_customer_phone on conversation_states(customer_phone);
create index if not exists ix_conversation_states_state on conversation_states(state);
