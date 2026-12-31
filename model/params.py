"""Blue-tongue skink terrarium: single source of dimensions (mm).
Origin: centre of footprint, z=0 at the bottom of the feet. x = length, -y = front (glass)."""
L, D, H = 1240, 650, 800          # outside; 1240 lets the long panels be cut across a 1250 board
PLY, INS, LIN = 12, 20, 5         # betonplex, insulation, PVC liner
CAL = 6                           # calcium-silicate board lining the lamp box
WALL = PLY + INS + LIN            # 37
FEET = 20
XI = L/2 - WALL                   # inner half length
YI = D/2 - WALL                   # inner half depth
Z_FLOOR = FEET + WALL             # top of liner floor
DRAIN = 30                        # clay-pebble drainage layer
SUB = 140                         # drainage + soil, average
Z_SUB = Z_FLOOR + SUB
Z_DAM = 227                       # top of the front board under the glass
Z_CEIL = 650                      # bottom of canopy = top of glass opening
Z_LID = H - PLY                   # underside of the lid's ply
Z_CAV = Z_LID - INS - CAL         # inside top of lamp box
X_BAY = 300                       # lamp box | dry electronics bay
GLASS = 6
BASK_TOP = Z_SUB + 50             # basking slab surface
TERR_TOP = Z_SUB + 120            # top of the cool-end ledge
LAMP_X, LAMP_Y = -371, 24         # the one basking bulb
LAMP_FACE = 635                   # front of the bulb
UVB_Y, UVB_Z = 222, 690           # UVB tube centre
SKINK = 50                        # height of a skink's back above its feet
# fixed left window: opening in the side panel, level with the front glass; pane sits behind the panel
WIN_Y0, WIN_Y1 = -D/2 + 45, D/2 - 60
WIN_LAP = 12                      # glass overlap behind the panel, all round
WALL_GAP = 50                     # free air behind the box for the exhaust
