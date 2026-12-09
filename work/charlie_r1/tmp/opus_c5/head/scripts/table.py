import json,sys;d=json.load(open(sys.argv[1]));T=['drawing']+sys.argv[2:]
keys=['outline_iou','caphair_iou','rear_x','hair_low','hair_low_rear','cap_rear_low','cap_x','cap_edge_slope_deg','bare_neck_rows','hair_bottom_std','hair_width','hair_x','hair_L','caphair_area']
for v,row in d.items():
  print('==',v,'|',' | '.join(T))
  for k in keys:
    vals=[row[t].get(k) if t in row else None for t in T]
    if any(x is not None for x in vals):print(f'{k:20s}',vals)
