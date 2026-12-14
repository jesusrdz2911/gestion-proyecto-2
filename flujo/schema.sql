-- Esquema de la Clínica de Especialidades (PostgreSQL 15+ / Supabase)
-- Todos los datos son FICTICIOS. Ejecutar completo en el SQL Editor de Supabase.

do $$ begin
  if not exists (select from pg_roles where rolname = 'rol_recepcion') then create role rol_recepcion nologin; end if;
  if not exists (select from pg_roles where rolname = 'rol_medico')    then create role rol_medico nologin;    end if;
  if not exists (select from pg_roles where rolname = 'rol_directora') then create role rol_directora nologin; end if;
end $$;

create table sucursales (nombre text primary key);

create table medicos (
  id serial primary key,
  nombre text not null,
  email text not null,
  especialidad text
);

-- Un médico atiende en UNA sucursal por día de la semana (0 = lunes ... 6 = domingo)
create table horarios (
  medico_id int not null references medicos(id),
  dia_semana smallint not null check (dia_semana between 0 and 6),
  sucursal text not null references sucursales(nombre),
  hora_inicio time not null,
  hora_fin time not null,
  primary key (medico_id, dia_semana)
);

create table pacientes (
  id serial primary key,
  nombre text not null,
  email text not null unique,
  folio text unique,
  tiene_seguro boolean not null default false,
  aseguradora text,
  aviso_privacidad_enviado_at timestamptz
);

create table citas (
  id serial primary key,
  paciente_id int not null references pacientes(id),
  medico_id int not null references medicos(id),
  sucursal text not null references sucursales(nombre),
  inicio timestamptz not null,
  fin timestamptz not null,
  -- Agendada | Confirmada | Cancelada por falta de confirmación | Cancelada
  estado text not null default 'Agendada',
  recordatorio_enviado_at timestamptz,
  confirmada_at timestamptz,
  -- Autorizada | Pendiente de autorización | Pago directo confirmado
  estado_seguro text,
  seguro_verificado_at timestamptz,
  aviso_pago_enviado_at timestamptz,
  creada_at timestamptz not null default now()
);
create index on citas (medico_id, inicio);

create table lista_espera (
  id serial primary key,
  paciente_id int not null references pacientes(id),
  medico_id int not null references medicos(id),
  sucursal text not null references sucursales(nombre),
  creada_at timestamptz not null default now(),
  atendida boolean not null default false
);

create table autorizaciones (
  id serial primary key,
  paciente_id int not null references pacientes(id),
  cita_id int references citas(id),
  folio_autorizacion text not null,
  recibida_at timestamptz not null default now()
);

-- Resultados clínicos: SOLO el médico tratante (RLS) y el servicio de automatización
create table resultados (
  id serial primary key,
  paciente_id int not null references pacientes(id),
  medico_id int not null references medicos(id),
  tipo_estudio text,
  archivo_nombre text,
  pdf bytea not null,
  clave_origen text not null unique,
  recibido_at timestamptz not null default now()
);

create table resultados_sin_asignar (
  id serial primary key,
  clave_origen text not null unique,
  remitente text,
  archivo_nombre text,
  motivo text not null,
  pdf bytea,
  recibido_at timestamptz not null default now()
);

create table notificaciones (
  id serial primary key,
  destinatario_tipo text not null check (destinatario_tipo in ('paciente','medico','directora','recepcion')),
  destinatario_email text not null,
  medico_id int references medicos(id),
  asunto text not null,
  cuerpo text not null,
  resultado_id int references resultados(id),
  estado text not null check (estado in ('Encolado','Enviado')),
  liberar_en timestamptz,
  enviado_en timestamptz,
  creado_en timestamptz not null default now()
);

create table correos_procesados (
  message_id text primary key,
  procesado_en timestamptz not null default now()
);

-- Bitácora INMUTABLE (RF-11)
create table bitacora (
  id bigserial primary key,
  ts timestamptz not null default now(),
  evento text not null,
  entidad text,
  entidad_id text,
  medico_id int references medicos(id),
  detalle text
);

create function bitacora_inmutable() returns trigger language plpgsql as $$
begin
  raise exception 'La bitácora es inmutable (no se permite % )', tg_op;
end $$;

create trigger bitacora_no_update before update or delete on bitacora
  for each row execute function bitacora_inmutable();
create trigger bitacora_no_truncate before truncate on bitacora
  for each statement execute function bitacora_inmutable();

-- Vista para la Directora Médica: solo metadatos, sin contenido clínico
create view v_bitacora_directora as
  select b.ts, b.evento, b.entidad, b.entidad_id, m.nombre as medico_destinatario, b.detalle
  from bitacora b left join medicos m on m.id = b.medico_id;

-- ---------------------------------------------------------------- permisos por rol (RNF-01)
grant usage on schema public to rol_recepcion, rol_medico, rol_directora;
revoke all on all tables in schema public from rol_recepcion, rol_medico, rol_directora;

-- Recepción: agenda y estatus administrativo. SIN acceso a resultados ni bitácora clínica.
grant select on sucursales, medicos, horarios, citas, lista_espera to rol_recepcion;
grant select (id, nombre, email, tiene_seguro) on pacientes to rol_recepcion;

-- Médicos: su agenda y SUS resultados (filtrados por RLS con app.medico_id)
grant select on sucursales, medicos, horarios, citas to rol_medico;
grant select (id, nombre, folio) on pacientes to rol_medico;
grant select on resultados to rol_medico;

-- Directora: auditoría (metadatos) y configuración; NO lee resultados clínicos
grant select on sucursales, medicos, horarios, citas, lista_espera, notificaciones to rol_directora;
grant select (id, nombre, email, tiene_seguro, aseguradora) on pacientes to rol_directora;
grant select on v_bitacora_directora to rol_directora;
grant select (id, clave_origen, remitente, archivo_nombre, motivo, recibido_at) on resultados_sin_asignar to rol_directora;

alter table resultados enable row level security;
create policy medico_ve_sus_resultados on resultados for select to rol_medico
  using (medico_id = nullif(current_setting('app.medico_id', true), '')::int);

alter table citas enable row level security;
create policy medico_ve_su_agenda on citas for select to rol_medico
  using (medico_id = nullif(current_setting('app.medico_id', true), '')::int);
create policy resto_ve_citas on citas for select to rol_recepcion, rol_directora using (true);
