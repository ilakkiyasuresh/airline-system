-- sample_data.sql
INSERT INTO airports (code, name, city, country) VALUES
('DEL','Indira Gandhi Intl','New Delhi','India'),
('BOM','Chhatrapati Shivaji Intl','Mumbai','India'),
('BLR','Kempegowda Intl','Bengaluru','India');

INSERT INTO airplanes (model, registration, capacity) VALUES
('Airbus A320','VT-AAA',180),
('Boeing 737','VT-BBB',160);

INSERT INTO flights (flight_number, airplane_id, origin_id, destination_id, depart_time, arrive_time, base_price) VALUES
('AI101',1,1,2,'2025-11-01T06:00:00','2025-11-01T08:00:00',5000),
('AI102',2,2,1,'2025-11-01T10:00:00','2025-11-01T12:00:00',4800),
('AI201',1,1,3,'2025-11-02T07:30:00','2025-11-02T09:15:00',4200);
