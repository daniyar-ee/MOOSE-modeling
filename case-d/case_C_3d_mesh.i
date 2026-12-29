[Mesh]
  [hex_cell]
    type = PolygonConcentricCircleMeshGenerator
    num_sides = 6
    polygon_size = 0.01391
    polygon_size_style = apothem
    num_sectors_per_side = '6 6 6 6 6 6'

    ring_radii = '0.0097 0.0105 0.0107'
    ring_intervals = '1 3 1'
    ring_block_ids = '10 1 20'
    ring_block_names = 'interior steel gap'

    background_intervals = 6
    background_block_ids = 2
    background_block_names = graphite

    preserve_volumes = false
    external_boundary_name = graphite_outer
  []

  [steel_inner]
    type = SideSetsBetweenSubdomainsGenerator
    input = hex_cell
    primary_block = steel
    paired_block = interior
    new_boundary = steel_inner
  []

  [steel_outer]
    type = SideSetsBetweenSubdomainsGenerator
    input = steel_inner
    primary_block = steel
    paired_block = gap
    new_boundary = steel_outer
  []

  [graphite_inner]
    type = SideSetsBetweenSubdomainsGenerator
    input = steel_outer
    primary_block = graphite
    paired_block = gap
    new_boundary = graphite_inner
  []

  [remove_voids]
    type = BlockDeletionGenerator
    input = graphite_inner
    block = '10 20'
  []

  [extrude]
    type = AdvancedExtruderGenerator
    input = remove_voids
    heights = 1.6
    num_layers = 32
    direction = '0 0 1'
    bottom_boundary = bottom
    top_boundary = top
  []
[]
