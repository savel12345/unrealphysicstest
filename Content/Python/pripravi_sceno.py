import unreal

ROOT = "/Game/Fizika"
LEVEL = ROOT + "/L_Fizika"
FOLDER = "Fizika"
DROP_Z = 550.0
BOX_SIZE = 50.0

CUBE = "/Engine/BasicShapes/Cube.Cube"
SPHERE = "/Engine/BasicShapes/Sphere.Sphere"

assets = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def get_or_create(name, asset_class, factory):
    path = f"{ROOT}/{name}"
    if assets.does_asset_exist(path):
        return assets.load_asset(path), False
    asset = tools.create_asset(name, ROOT, asset_class, factory)
    if asset is None:
        raise RuntimeError(f"Ni bilo mogoce ustvariti: {path}")
    return asset, True


def physical_material(name, restitution, multiply=False):
    material, _ = get_or_create(name, unreal.PhysicalMaterial, unreal.PhysicalMaterialFactoryNew())
    material.set_editor_property("restitution", restitution)
    if multiply:
        material.set_editor_property("override_restitution_combine_mode", True)
        material.set_editor_property("restitution_combine_mode", unreal.FrictionCombineMode.MULTIPLY)
    assets.save_loaded_asset(material)
    return material


def color_material(name, red, green, blue):
    material, created = get_or_create(name, unreal.Material, unreal.MaterialFactoryNew())
    if created:
        library = unreal.MaterialEditingLibrary
        node = library.create_material_expression(material, unreal.MaterialExpressionConstant3Vector, -300, 0)
        node.set_editor_property("constant", unreal.LinearColor(red, green, blue, 1.0))
        library.connect_material_property(node, "", unreal.MaterialProperty.MP_BASE_COLOR)
        library.recompile_material(material)
        assets.save_loaded_asset(material)
    return material


def ball_blueprint(name):
    factory = unreal.BlueprintFactory()
    factory.set_editor_property("parent_class", unreal.StaticMeshActor)
    blueprint, created = get_or_create(name, unreal.Blueprint, factory)
    if created:
        assets.save_loaded_asset(blueprint)
    return assets.load_blueprint_class(f"{ROOT}/{name}")


def open_level():
    if assets.does_asset_exist(LEVEL):
        opened = levels.load_level(LEVEL)
        for actor in actors.get_all_level_actors():
            if str(actor.get_folder_path()) == FOLDER:
                actors.destroy_actor(actor)
    else:
        opened = levels.new_level(LEVEL)
    if not opened:
        raise RuntimeError(f"Ni bilo mogoce odpreti: {LEVEL}")


def spawn(actor_class, label, x, y, z, pitch=0.0, yaw=0.0):
    rotation = unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw)
    actor = actors.spawn_actor_from_class(actor_class, unreal.Vector(x, y, z), rotation)
    if actor is None:
        raise RuntimeError(f"Ni bilo mogoce postaviti: {label}")
    actor.set_actor_label(label)
    actor.set_folder_path(FOLDER)
    return actor


def setup_mesh(actor, mesh, color, scale, physical=None, mass=None):
    component = actor.static_mesh_component
    if mass is not None:
        component.set_mobility(unreal.ComponentMobility.MOVABLE)
    component.set_static_mesh(assets.load_asset(mesh))
    component.set_material(0, color)
    actor.set_actor_scale3d(unreal.Vector(*scale))
    if physical is not None:
        component.set_phys_material_override(physical)
    if mass is not None:
        component.set_collision_profile_name("PhysicsActor")
        component.set_simulate_physics(True)
        component.set_enable_gravity(True)
        component.set_mass_override_in_kg("None", mass, True)


def box_stack(center_y, color):
    scale = BOX_SIZE / 100.0
    step = BOX_SIZE + 2.0
    for layer in range(2):
        for row in range(3):
            for column in range(3):
                box = spawn(
                    unreal.StaticMeshActor,
                    f"Skatla_{int(abs(center_y))}_{layer}{row}{column}",
                    (row - 1) * step,
                    center_y + (column - 1) * step,
                    BOX_SIZE / 2.0 + layer * BOX_SIZE,
                )
                setup_mesh(box, CUBE, color, (scale, scale, scale), mass=5.0)


def main():
    bounce_none = physical_material("PM_Odboj0", 0.0)
    bounce_half = physical_material("PM_Odboj5", 0.5)
    physical_material("PM_Odboj9", 0.9)
    ground = physical_material("PM_Tla", 1.0, multiply=True)

    red = color_material("M_Rdeca", 0.8, 0.05, 0.03)
    blue = color_material("M_Modra", 0.03, 0.15, 0.8)
    gray = color_material("M_Siva", 0.25, 0.25, 0.25)
    brown = color_material("M_Rjava", 0.45, 0.22, 0.08)

    ball_class = ball_blueprint("BP_Telo")
    reference_class = ball_blueprint("BP_Primerjava")

    open_level()

    spawn(unreal.DirectionalLight, "Sonce", 0.0, 0.0, 1000.0, pitch=-45.0, yaw=30.0)
    spawn(unreal.SkyAtmosphere, "Nebo", 0.0, 0.0, 0.0)
    sky_light = spawn(unreal.SkyLight, "Svetloba_neba", 0.0, 0.0, 800.0)
    sky_light.light_component.set_editor_property("real_time_capture", True)

    floor = spawn(unreal.StaticMeshActor, "Tla", 0.0, 0.0, -50.0)
    setup_mesh(floor, CUBE, gray, (40.0, 40.0, 1.0), physical=ground)

    ball = spawn(ball_class, "Telo", 0.0, 0.0, DROP_Z)
    setup_mesh(ball, SPHERE, red, (1.0, 1.0, 1.0), physical=bounce_half, mass=10.0)
    ball.set_editor_property("auto_receive_input", unreal.AutoReceiveInput.PLAYER0)

    reference = spawn(reference_class, "Primerjava", 0.0, 300.0, DROP_Z)
    setup_mesh(reference, SPHERE, blue, (1.0, 1.0, 1.0), physical=bounce_half, mass=10.0)
    reference.set_editor_property("auto_receive_input", unreal.AutoReceiveInput.PLAYER0)

    for label, mass, y in (("Krogla_1kg", 1.0, -400.0), ("Krogla_100kg", 100.0, -800.0)):
        box_stack(y, brown)
        falling = spawn(unreal.StaticMeshActor, label, 0.0, y, DROP_Z)
        setup_mesh(falling, SPHERE, blue, (1.0, 1.0, 1.0), physical=bounce_none, mass=mass)

    camera = spawn(unreal.CameraActor, "Kamera", -1400.0, -250.0, 350.0)
    camera.set_editor_property("auto_activate_for_player", unreal.AutoReceiveInput.PLAYER0)

    levels.save_current_level()
    unreal.log("Scena je pripravljena: " + LEVEL)


main()
