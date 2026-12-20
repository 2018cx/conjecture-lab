# VHS tape to render a crisp 15-second demo GIF for README & launch posts
# Install VHS: https://github.com/charmbracelet/vhs
# Render: vhs assets/demo.tape

Output assets/demo.gif

Require conjecture-lab

Set Shell "bash"
Set FontSize 16
Set Width 1200
Set Height 640
Set Padding 24
Set Theme "Catppuccin Mocha"
Set TypingSpeed 35ms

Type "conjecture-lab quickstart"
Enter
Sleep 4s

Type "conjecture-lab net status"
Enter
Sleep 4s

Type "conjecture-lab mcp --list-tools"
Enter
Sleep 5s
