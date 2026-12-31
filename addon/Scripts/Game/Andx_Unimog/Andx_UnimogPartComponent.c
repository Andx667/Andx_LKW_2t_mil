[ComponentEditorProps(category: "Andx/LKW 2t mil", description: "Hides an attached part once its vehicle is destroyed, or swaps it for a burnt one, and gives it the markings of its truck")]
class Andx_UnimogPartComponentClass : Andx_CorePartComponentClass
{
}

//! Part from Andx Core that carries emblems and signs of its truck
class Andx_UnimogPartComponent : Andx_CorePartComponent
{
	//------------------------------------------------------------------------------------------------
	override protected void OnNewModel(IEntity owner)
	{
		Andx_UnimogMarkingsComponent.Mark(owner);
	}
}
