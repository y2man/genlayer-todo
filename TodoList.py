# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }

from genlayer import *


class Contract(gl.Contract):
	tasks: DynArray[str]
	descriptions: DynArray[str]
	done: DynArray[bool]
	priorities: DynArray[str]
	categories: DynArray[str]
	timestamps: DynArray[u256]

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
		return "created"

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
