# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }

from genlayer import *


class Contract(gl.Contract):
	tasks: DynArray[str]
	descriptions: DynArray[str]
	done: DynArray[bool]
	priorities: DynArray[str]
	categories: DynArray[str]
	timestamps: DynArray[u256]
	owners: DynArray[str]
	events: DynArray[str]

	def __init__(self):
		pass

	@gl.public.write
	def add_task(self, task: str) -> None:
		self.tasks.append(task)
		self.descriptions.append("")
		self.done.append(False)
		self.priorities.append("medium")
		self.categories.append("general")
		self.timestamps.append(u256(0))
		self.owners.append("")
		self.events.append("")

	@gl.public.write
	def add_task_with_details(self, task: str, description: str, priority: str, category: str) -> str:
		if priority not in ["high", "medium", "low"]:
			return "invalid_priority"
		self.tasks.append(task)
		self.descriptions.append(description)
		self.done.append(False)
		self.priorities.append(priority)
		self.categories.append(category)
		self.timestamps.append(u256(0))
		self.owners.append("")
		self.events.append("")
		return "created"

	@gl.public.write
	def assign_owner(self, index: u256, owner: str) -> str:
		if 0 <= index < len(self.tasks):
			self.owners[index] = owner
			self.events[index] = self.events[index] + f"ASSIGN:{owner};"
			return "assigned"
		return "error"

	@gl.public.write
	def set_timestamp(self, index: u256, ts: u256) -> str:
		if 0 <= index < len(self.tasks):
			self.timestamps[index] = ts
			self.events[index] = self.events[index] + f"TS:{ts};"
			return "updated"
		return "error"

	@gl.public.write
	def add_history_event(self, index: u256, event: str) -> str:
		if 0 <= index < len(self.tasks):
			self.events[index] = self.events[index] + event + ";"
			return "ok"
		return "error"

	@gl.public.write
	def toggle_task(self, index: u256) -> str:
		if 0 <= index < len(self.tasks):
			self.done[index] = not self.done[index]
			return "updated"
		return "error"

	@gl.public.write
	def delete_task(self, index: u256) -> str:
		if 0 <= index < len(self.tasks):
			self.tasks.pop(index)
			self.descriptions.pop(index)
			self.done.pop(index)
			self.priorities.pop(index)
			self.categories.pop(index)
			self.timestamps.pop(index)
			return "deleted"
		return "error"

	@gl.public.write
	def update_task_name(self, index: u256, new_name: str) -> str:
		if 0 <= index < len(self.tasks):
			self.tasks[index] = new_name
			return "updated"
		return "error"

	@gl.public.write
	def update_task_priority(self, index: u256, priority: str) -> str:
		if 0 <= index < len(self.tasks):
			if priority not in ["high", "medium", "low"]:
				return "invalid_priority"
			self.priorities[index] = priority
			return "updated"
		return "error"

	@gl.public.write
	def update_task_category(self, index: u256, category: str) -> str:
		if 0 <= index < len(self.tasks):
			self.categories[index] = category
			return "updated"
		return "error"

	@gl.public.write
	def auto_assign_priority(self, index: u256) -> str:
		# Use an LLM to recommend a priority for a task (high/medium/low)
		if 0 <= index < len(self.tasks):
			prompt = (
				"You are an assistant that assigns a single priority (high, medium, low) to a task given its title and description. "
				"Return only one word: high, medium, or low.\n"
				f"Title: {self.tasks[index]}\nDescription: {self.descriptions[index]}\n"
			)
			resp: str = gl.nondet.exec_prompt(prompt)
			if not resp:
				return "no_change"
			r = resp.strip().lower()
			if r in ["high", "medium", "low"]:
				self.priorities[index] = r
				return r
			return "no_change"
		return "error"

	@gl.public.view
	def summarize_tasks(self) -> str:
		# Ask an LLM to produce a short human-friendly summary of current tasks
		if len(self.tasks) == 0:
			return "no_tasks"
		prompt = "Summarize the following todo list into 2-3 short sentences. Provide highlights and suggested focus.\n"
		for index, task in enumerate(self.tasks):
			status = "done" if self.done[index] else "todo"
			prompt += f"Task {index}: {self.tasks[index]}. Description: {self.descriptions[index]}. Status: {status}. Priority: {self.priorities[index]}.\n"
		resp: str = gl.nondet.exec_prompt(prompt)
		if not resp:
			return ""
		return resp

	@gl.public.write
	def generate_title(self, index: u256) -> str:
		if 0 <= index < len(self.tasks):
			prompt = f"Generate a concise 3-6 word title for this task: Title: {self.tasks[index]}. Description: {self.descriptions[index]}"
			resp: str = gl.nondet.exec_prompt(prompt)
			if resp:
				self.tasks[index] = resp.strip()
				self.events[index] = self.events[index] + f"GEN_TITLE;"
				return self.tasks[index]
		return "error"

	@gl.public.view
	def detect_duplicates(self) -> dict[str, str]:
		# Ask the model to detect pairs of similar tasks
		if len(self.tasks) < 2:
			return {}
		prompt = "Identify any duplicate or highly similar tasks by index. Return lines of the form 'i-j' for similar pairs.\n"
		for i, t in enumerate(self.tasks):
			prompt += f"{i}: {t} -- {self.descriptions[i]}\n"
		resp: str = gl.nondet.exec_prompt(prompt)
		result: dict[str, str] = {}
		if not resp:
			return result
		lines = resp.splitlines()
		for ln in lines:
			ln = ln.strip()
			if "-" in ln:
				parts = ln.split("-")
				if len(parts) >= 2:
					result[parts[0].strip()] = parts[1].strip()
		return result

	@gl.public.write
	def merge_similar(self, keep_index: u256, remove_index: u256) -> str:
		if 0 <= keep_index < len(self.tasks) and 0 <= remove_index < len(self.tasks) and keep_index != remove_index:
			# merge descriptions and mark removed
			self.descriptions[keep_index] = self.descriptions[keep_index] + " | " + self.descriptions[remove_index]
			if self.done[remove_index]:
				self.done[keep_index] = True
			# remove the other index
			self.tasks.pop(remove_index)
			self.descriptions.pop(remove_index)
			self.done.pop(remove_index)
			self.priorities.pop(remove_index)
			self.categories.pop(remove_index)
			self.timestamps.pop(remove_index)
			self.owners.pop(remove_index)
			self.events.pop(remove_index)
			self.events[keep_index] = self.events[keep_index] + f"MERGE_FROM:{remove_index};"
			return "merged"
		return "error"

	@gl.public.view
	def translate_task(self, index: u256, lang: str) -> str:
		if 0 <= index < len(self.tasks):
			prompt = f"Translate the following text to {lang}. Text: {self.tasks[index]}. Description: {self.descriptions[index]}"
			resp: str = gl.nondet.exec_prompt(prompt)
			if resp:
				return resp
		return ""

	@gl.public.view
	def recommend_action(self, index: u256) -> str:
		if 0 <= index < len(self.tasks):
			prompt = f"Given this task and its description, recommend the next concrete action (one sentence): {self.tasks[index]}. {self.descriptions[index]}"
			resp: str = gl.nondet.exec_prompt(prompt)
			if resp:
				return resp
		return ""

	@gl.public.view
	def export_tasks(self) -> str:
		# Simple CSV export as a string
		rows: DynArray[str] = DynArray[str]()
		for i, t in enumerate(self.tasks):
			rows.append(f"{i},\"{t}\",\"{self.descriptions[i]}\",{self.priorities[i]},{self.categories[i]},{self.done[i]}")
		return "\n".join(rows)

	@gl.public.write
	def import_tasks(self, csv_text: str) -> str:
		# Import rows from the CSV format produced by export_tasks
		lines = csv_text.split("\n")
		count: u256 = u256(0)
		for ln in lines:
			if not ln:
				continue
			parts = ln.split(",")
			if len(parts) >= 6:
				# parts: index, title, description, priority, category, done
				title = parts[1].strip().strip('"')
				desc = parts[2].strip().strip('"')
				priority = parts[3].strip()
				category = parts[4].strip()
				done_flag = parts[5].strip().lower() == 'true'
				self.tasks.append(title)
				self.descriptions.append(desc)
				self.done.append(done_flag)
				self.priorities.append(priority)
				self.categories.append(category)
				self.timestamps.append(u256(0))
				self.owners.append("")
				self.events.append("")
				count = count + u256(1)
		return f"imported_{count}"

	@gl.public.write
	def clear_completed(self) -> str:
		count: u256 = u256(0)
		index: u256 = u256(0)
		while index < len(self.done):
			if self.done[index]:
				self.tasks.pop(index)
				self.descriptions.pop(index)
				self.done.pop(index)
				self.priorities.pop(index)
				self.categories.pop(index)
				self.timestamps.pop(index)
				count = count + u256(1)
			else:
				index = index + u256(1)
		return f"cleared_{count}"

	@gl.public.view
	def get_task_count(self) -> u256:
		return u256(len(self.tasks))

	@gl.public.view
	def get_completed_count(self) -> u256:
		count: u256 = u256(0)
		for done_status in self.done:
			if done_status:
				count = count + u256(1)
		return count

	@gl.public.view
	def get_tasks(self) -> dict[str, str]:
		result: dict[str, str] = {}
		for index, task in enumerate(self.tasks):
			status = "done" if self.done[index] else "todo"
			priority = self.priorities[index]
			category = self.categories[index]
			description = self.descriptions[index]
			result[str(index)] = f"[{priority}] {task} ({category}) - {status}"
			if description:
				result[str(index)] = result[str(index)] + f" | {description}"
		return result

	@gl.public.view
	def get_task_details(self, index: u256) -> dict[str, str]:
		result: dict[str, str] = {}
		if 0 <= index < len(self.tasks):
			result["task"] = self.tasks[index]
			result["description"] = self.descriptions[index]
			result["priority"] = self.priorities[index]
			result["category"] = self.categories[index]
			result["status"] = "done" if self.done[index] else "todo"
		return result

	@gl.public.view
	def get_tasks_by_priority(self, priority: str) -> dict[str, str]:
		result: dict[str, str] = {}
		for index, p in enumerate(self.priorities):
			if p == priority:
				status = "done" if self.done[index] else "todo"
				result[str(index)] = f"[{priority}] {self.tasks[index]} - {status}"
		return result

	@gl.public.view
	def get_tasks_by_category(self, category: str) -> dict[str, str]:
		result: dict[str, str] = {}
		for index, cat in enumerate(self.categories):
			if cat == category:
				status = "done" if self.done[index] else "todo"
				result[str(index)] = f"{self.tasks[index]} ({cat}) - {status}"
		return result
