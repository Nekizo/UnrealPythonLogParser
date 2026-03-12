#Pivot centralizer
pairs = [('Alice', 25), ('Bob', 30)]

for name, age in pairs:
    print(f"{name} is {age}")
exit()
c=compile("print(x)","","eval")
a=[eval(c) for x in range(9)]
exit()
import unreal

blueprint_class:unreal.Class=unreal.EditorAssetLibrary.find_asset_data(
    '/Game/Bluprints/Level/Props/BP_QuiveringObject.BP_QuiveringObject').get_asset().generated_class()
# print(blueprint_class)

# Get all StaticMeshActors in the current level
world = unreal.EditorLevelLibrary.get_editor_world()
actors:unreal.Array = unreal.GameplayStatics.get_all_actors_of_class(world, blueprint_class)


# Print the number of actors found
print(f"Found {len(actors)} {blueprint_class.get_class_path_name().asset_name}")


actor:unreal.Actor=actors[0]
static_meshes:unreal.Array=actor.get_components_by_class(unreal.StaticMeshComponent)

vector_sum=unreal.Vector(0,0,0)
for static_mesh in static_meshes:
    location:unreal.Vector= static_mesh.get_world_location()
    vector_sum+=location

avrage_location:unreal.Vector=(vector_sum/len(static_meshes))+unreal.Vector(0,0,5)

actor_location=actor.get_actor_location()
print(actor_location)
actor.set_actor_location(avrage_location,False,False)
print(dir(unreal))
difrent_location=actor_location-avrage_location
# unreal.StaticMeshComponent.set_
unreal.__file__
from unreal import _ObjectBase

for static_mesh in static_meshes:
    scene_component=unreal._ObjectBase.cast(unreal.SceneComponent,static_mesh)
    scene_component.add_world_location(-difrent_location)

