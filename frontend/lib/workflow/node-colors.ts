const NODE_COLOR_CLASSES: Record<string, string> = {
  http_request: "border-blue-500 bg-blue-500/10 text-blue-700 dark:text-blue-300",
  llm_call: "border-purple-500 bg-purple-500/10 text-purple-700 dark:text-purple-300",
  if: "border-yellow-500 bg-yellow-500/10 text-yellow-800 dark:text-yellow-300",
  set_variable: "border-gray-500 bg-gray-500/10 text-gray-700 dark:text-gray-300",
  send_telegram: "border-green-500 bg-green-500/10 text-green-700 dark:text-green-300",
  run_script: "border-orange-500 bg-orange-500/10 text-orange-700 dark:text-orange-300",
  script: "border-orange-500 bg-orange-500/10 text-orange-700 dark:text-orange-300",
};

export function getNodeColorClass(type: string): string {
  return (
    NODE_COLOR_CLASSES[type] ??
    "border-border bg-muted text-foreground"
  );
}
