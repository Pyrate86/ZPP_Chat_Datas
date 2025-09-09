import json
import re
import time

year = "2025"

files = [f"{year}/01 - [9-5-25] ZEventPlays - ZEvent joue à Pokémon Soul Silver ! - Chat.json", f"{year}/02 - [9-5-25] ZEventPlays - ZEvent 2025 joue à Pokémon version Blanche ! - Chat.json", f"{year}/03 - [9-7-25] ZEventPlays - ZEvent 2025 joue à Pokémon version Blanche ! - Chat.json"]

# files = [f"{year}/01 - TEST.json"]

class User:
	def __init__(self, _id, name):
		self.id = _id
		self.name = name
		self.messages = []
		self.stats = {"a":0, "b":0, "x":0, "y":0, "start":0, "select":0, "haut":0, "bas":0, "gauche":0, "droite":0, "l":0, "r":0, "autre":0}
		self.stats_anar = {"a":0, "b":0, "x":0, "y":0, "start":0, "select":0, "haut":0, "bas":0, "gauche":0, "droite":0, "l":0, "r":0, "autre":0}
		self.stats_demo = {"a":0, "b":0, "x":0, "y":0, "start":0, "select":0, "haut":0, "bas":0, "gauche":0, "droite":0, "l":0, "r":0, "autre":0}
		self.stats_demo_wo_dbls = {"a":0, "b":0, "x":0, "y":0, "start":0, "select":0, "haut":0, "bas":0, "gauche":0, "droite":0, "l":0, "r":0, "autre":0}
		self.stats_demo_dbls = {"a":0, "b":0, "x":0, "y":0, "start":0, "select":0, "haut":0, "bas":0, "gauche":0, "droite":0, "l":0, "r":0, "autre":0}
		self.stats_emotes = {}

	def add_message(self, time, display_name, mode, body, emoticones=None, badges=None, color=None, useless=False):
		self.messages.append(Message(time, display_name, mode, body, emoticones, badges, color, useless))


class Message:
	def __init__(self, time, display_name, mode, body, emoticones=None, badges=None, color=None, useless=False):
		self.msg_time = time
		self.msg_body = body
		self.msg_emoticones = emoticones

		self.user_display_name = display_name
		self.user_badges = badges
		self.user_color = color

		self.mode = mode
		self.useless = useless


def get_messages(filename, time_offset=0, last=False):
	global current_mode, nb_anar, time_anar, nb_demo, time_demo

	with open(filename, 'r', encoding="utf8") as file:
		json_data = json.load(file)

	pos = 0
	msg_dbls = []
	for comment in json_data["comments"]:
		user_id = comment["commenter"]["_id"]
		user_name = comment["commenter"]["name"]

		msg_Dname = comment["commenter"]["display_name"]
		msg_time = comment["content_offset_seconds"]
		msg_fragments = comment["message"]["fragments"]
		msg_body = re.sub(r"\\\\", r"\\", comment["message"]["body"])
		msg_badges = comment["message"]["user_badges"]
		msg_color = comment["message"]["user_color"]

		emoticones = {}

		for frags in msg_fragments:
			text = frags["text"]
			if frags["emoticon"] :
				if text not in emoticones:
					emoticones[text] = 1
				else:
					emoticones[text] += 1

		if user_name == "zeventplays" :
			if "Anarchie" in msg_body:
				current_mode = "Anarchy"
				time_demo += (msg_time + time_offset) - timeline_mode[-1]
				nb_demo += 1
				timeline_mode.append(msg_time + time_offset)
			elif "Démocratie" in msg_body:
				current_mode = "Democracy"
				time_anar += (msg_time + time_offset) - timeline_mode[-1]
				nb_anar += 1
				timeline_mode.append(msg_time + time_offset)
			elif "Vote ouvert" in msg_body:
				msg_dbls = []

		if user_id not in scrapped_msg:
			scrapped_msg[user_id] = User(user_id, user_name)
			link_id_name[user_name] = user_id

		tmp_stat = {"a":0, "b":0, "x":0, "y":0, "start":0, "select":0, "haut":0, "bas":0, "gauche":0, "droite":0, "l":0, "r":0, "autre":0}

		useless = False
		if check_cmd(scrapped_msg[user_id],msg_body, tmp_stat) and user_name != "ZEventPlays": # Check if msg_body is a command and not ZEventPlays
			if user_id in msg_dbls: useless = True # if it's the 2nd or more command, it's useless


		if check_cmd(scrapped_msg[user_id],msg_body, tmp_stat):
			if user_id not in msg_dbls and user_name != "ZEventPlays":
				msg_dbls.append(user_id)

		scrapped_msg[user_id].add_message(msg_time + time_offset, msg_Dname, current_mode, msg_body, emoticones=emoticones, useless=useless)

		pos += 1
		if (pos == len(json_data["comments"])):
			if last:
				if current_mode == "Democracy":
					if last :time_demo += (msg_time + time_offset)- timeline_mode[-1]
					nb_demo += 1
				elif current_mode == "Anarchy":
					time_anar += (msg_time + time_offset) - timeline_mode[-1]
					nb_anar += 1
			timeline_mode.append(msg_time + time_offset)

def check_cmd(user, msg_body, stat):
	if (user.name == "zeventplays") :
		if msg_body.lower().startswith("bravo"): msg_body = msg_body.split(':')[-1].strip()
		else: return False
	if msg_body.lower().startswith("start"): stat['start'] += 1
	elif msg_body.lower().startswith("select"): stat['select'] += 1
	elif msg_body.lower().startswith("haut"): stat['haut'] += 1
	elif msg_body.lower().startswith("up"): stat['haut'] += 1
	elif msg_body.lower().startswith("bas"): stat['bas'] += 1
	elif msg_body.lower().startswith("down"): stat['bas'] += 1
	elif msg_body.lower().startswith("gauche"): stat['gauche'] += 1
	elif msg_body.lower().startswith("left"): stat['gauche'] += 1
	elif msg_body.lower().startswith("droite"): stat['droite'] += 1
	elif msg_body.lower().startswith("right"): stat['droite'] += 1
	elif msg_body.lower().startswith("b"): stat['b'] += 1
	elif msg_body.lower().startswith("a"): stat['a'] += 1
	elif msg_body.lower().startswith("x"): stat['x'] += 1
	elif msg_body.lower().startswith("y"): stat['y'] += 1
	elif msg_body.lower().startswith("l"): stat['l'] += 1
	elif msg_body.lower().startswith("r"): stat['r'] += 1
	else:
		stat["autre"] += 1
		if (user.name == "zeventplays") : print(msg_body)
		return False
	return True

def to_hms(s):
	m, s = divmod(s, 60)
	h, m = divmod(m, 60)
	return h, m, s

def print_time(h, m, s):
	return (f"{h:>02}h {m:>02}m {s:>02}s")


#
scrapped_msg = {} # dict | key = user_id / value = User
link_id_name = {} # dict | key = user_name / value = user_id
current_mode = "Anarchy"
timeline_mode = [0]
nb_anar = 0
time_anar = 0
nb_demo = 0
time_demo = 0


last = False
new_time = 0

for name in files:
	if name == files[-1]:
		last = True
	get_messages(name, new_time, last)
	new_time = timeline_mode[-1]
	timeline_mode = timeline_mode[:-1]

total_time = to_hms(timeline_mode[-1])
anar_hours = to_hms(time_anar)
demo_hours = to_hms(time_demo)
anar_moyenne = to_hms(time_anar // nb_anar)
demo_moyenne = to_hms(time_demo // nb_demo)

filename = year + "_ZPP_Datas.txt"

MegaphoneZ_total_count = 0
MegaphoneZ_max_count = 0
MegaphoneZ_max_name = "Personne"

with open(filename, 'w', encoding="utf8") as f:
	f.write(f"{nb_anar} Anarchies pour {nb_demo} Démocraties en {total_time[0]:>02d}h {total_time[1]:>02d}m {total_time[2]:>02d}s\n")
	f.write(f"\t- {print_time(anar_hours[0], anar_hours[1], anar_hours[2])} ({time_anar:>6d} secondes)   Anarchie   soit {print_time(anar_moyenne[0], anar_moyenne[1], anar_moyenne[2])} secondes par   Anarchie   en moyenne\n")
	f.write(f"\t- {print_time(demo_hours[0], demo_hours[1], demo_hours[2])} ({time_demo:>6d} secondes) Démocraties  soit {print_time(demo_moyenne[0], demo_moyenne[1], demo_moyenne[2])} secondes par Démocraties  en moyenne\n")
	f.write(103*('='))
	f.write("\n")
	top = 1
	scrapped_ordered = dict(sorted(scrapped_msg.items(), key=lambda item: len(item[1].messages), reverse=True))
	yy = {}

	for user in scrapped_ordered.values():
		total_msg, anar_msg, demo_msg, demo_wo_dbls_msg, demo_dbls_msg = 0, 0, 0, 0, 0
		alias = []

		MegaphoneZ_count = 0

		for m in user.messages:

			if m.user_display_name == "ZEventPlays":
				check_cmd(user, m.msg_body, user.stats_demo)

				if check_cmd(user, m.msg_body, user.stats):
					total_msg += 1

				if m.user_display_name not in alias:
					alias.append(m.user_display_name)
				continue

			total_msg += 1
			if m.mode == "Anarchy" :
				anar_msg+=1
				check_cmd(user, m.msg_body, user.stats_anar)
			elif m.mode == "Democracy" :
				demo_msg+=1
				check_cmd(user, m.msg_body, user.stats_demo)
				if user.name != "zeventplays":
					if m.useless:
						demo_dbls_msg+=1
						check_cmd(user, m.msg_body, user.stats_demo_dbls)
					else:
						demo_wo_dbls_msg+=1
						check_cmd(user, m.msg_body, user.stats_demo_wo_dbls)
			else:
				print(f"Error : {m.mode} n'est pas un mode reconnu")
				exit(-1)
			check_cmd(user, m.msg_body, user.stats)
			if m.user_display_name not in alias:
				alias.append(m.user_display_name)

			for k, v in m.msg_emoticones.items():
				if k == "MegaphoneZ" : MegaphoneZ_count += v
				if k not in user.stats_emotes:
					user.stats_emotes[k] = v
				else:
					user.stats_emotes[k] += v
		MegaphoneZ_total_count += MegaphoneZ_count
		if MegaphoneZ_count > MegaphoneZ_max_count:
			MegaphoneZ_max_count = MegaphoneZ_count
			MegaphoneZ_max_name = user.name

		user.stats_emotes = dict(sorted(user.stats_emotes.items(), key=lambda item: item[1], reverse=True))

		f.write(f"TOP {top} : ")
		f.write(user.name + " ")
		f.write(" AKA " + ", ".join(alias))
		f.write("\n")

		if (total_msg == 0) : total_msg = 1

		percent_anar = (anar_msg / total_msg) * 100
		percent_demo = (demo_msg / total_msg) * 100

		if user.name == "zeventplays":
			f.write("|=========|=========|\n")
			f.write("|Resultats|  Total  |\n")
			f.write("|des polls|         |\n")
			f.write("|=========|=========|\n")
			f.write(f"|         |  {total_msg:6d} |\n")
			f.write("|=========|=========|\n")
			for k,v in user.stats.items():
				if v != 0 :
					f.write(f"|  {k.title():>6} |  {v:6d} |\n")
			f.write("|=========|=========|\n")
		else:
			f.write(f"=> {"Anarchiste" if anar_msg > demo_msg else "Démocrate"}, ") # Anarchie ou Démocratie
			f.write(f"{"Droitard" if user.stats["droite"] > user.stats["gauche"] else "Gauchiste"} et ") # Droite ou Gauche
			f.write(f"{"Useless" if demo_dbls_msg > demo_wo_dbls_msg else "Utile"}\n") # % useless / msg_demo
			f.write("|=========|=========|============|============|============|============|\n")
			f.write("|  Input  |  Total  |  Anarchie  | Démocratie | Démo sans  |   Inputs   |\n")
			f.write(f"|         |         |   {percent_anar:05.2f}%  {" " if percent_anar < 100 else ""}|   {percent_demo:05.2f}%  {" " if percent_demo < 100 else ""}|  doublons  |   useless  |\n")
			f.write("|=========|=========|============|============|============|============|\n")
			f.write(f"|         |  {total_msg:6d} |   {anar_msg:6d}   |   {demo_msg:6d}   |   {demo_wo_dbls_msg:6d}   |   {demo_dbls_msg:6d}   |\n")
			f.write("|=========|=========|============|============|============|============|\n")
			for k,v in user.stats.items():
				if v != 0 :
					f.write(f"|  {k.title():>6} |  {v:6d} |   {user.stats_anar[k]:6d}   |   {user.stats_demo[k]:6d}   |   {user.stats_demo_wo_dbls[k]:6d}   |   {user.stats_demo_dbls[k]:6d}   |\n")
			f.write("|=========|=========|============|============|============|============|\n")
			f.write("\n")
			f.write("|==========================================================|============|\n")
			f.write("| Emoticone                                                |   Total    |\n")
			f.write("|==========================================================|============|\n")
			if user.stats_emotes:
				for k, v in user.stats_emotes.items():
					f.write(f"|  {k.title():<55} |   {v:6d}   |\n")
			else:
				f.write("|                                                          |          0 |\n")
			f.write("|==========================================================|============|\n")

		f.write(103*"-")
		f.write("\n")

		top+= 1

	f.write("|==========================================================|============|\n")
	f.write("|                                                          |   Total    |\n")
	f.write("|==========================================================|============|\n")
	f.write(f"|  MegaphoneZ                                              |   {MegaphoneZ_total_count:6d}   |\n")
	f.write(f"|  {MegaphoneZ_max_name:<55} |   {MegaphoneZ_max_count:6d}   |\n")
	f.write("|==========================================================|============|\n")

	# yy[user.name] = (user.stats["y"], total_msg, (user.stats["y"] / total_msg) * 100)
	# yy = dict(sorted(yy.items(), key=lambda item: item[1][2], reverse=True))
	# for user, data_y in yy.items():
	# 	print(f"{user} : {data_y[0]} Y sur {data_y[1]} messages ({data_y[2]:05.2f})%")

