def grp(ps):
  return 'GK' if 'Goal' in ps else 'CB' if 'Center Back' in ps else 'FB' if 'Back' in ps else 'DM' if 'Defensive' in ps else 'CM' if 'Center Midfield' in ps else 'AM' if 'Attacking' in ps else 'W' if ('Wing' in ps or 'Left Midfield' in ps or 'Right Midfield' in ps) else 'ST' if ('Forward' in ps or 'Striker' in ps) else '?'
