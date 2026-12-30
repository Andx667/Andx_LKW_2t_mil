[ComponentEditorProps(category: "Andx/LKW 2t mil", description: "Hides an attached part once its vehicle is destroyed, or swaps it for a burnt one")]
class Andx_UnimogPartComponentClass : ScriptComponentClass
{
}

//! The game replaces only the body by the wreck. Canvas, benches, hatch and gun hang on it as entities of their own and must follow.
class Andx_UnimogPartComponent : ScriptComponent
{
	[Attribute("", UIWidgets.ResourceNamePicker, desc: "Burnt model. Empty: the part vanishes", params: "xob")]
	protected ResourceName m_sWreckModel;

	protected static const int INTERVAL = 250;

	protected bool m_bDestroyed;
	protected bool m_bMarked;

	//------------------------------------------------------------------------------------------------
	//! \return true if the vehicle this entity belongs to is a wreck
	static bool IsWreck(notnull IEntity entity)
	{
		SCR_DamageManagerComponent damage = SCR_DamageManagerComponent.Cast(entity.GetRootParent().FindComponent(SCR_DamageManagerComponent));
		return damage && damage.GetState() == EDamageState.DESTROYED;
	}

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);

		if (GetGame().InPlayMode())
			GetGame().GetCallqueue().CallLater(Check, INTERVAL, true, owner);
	}

	//------------------------------------------------------------------------------------------------
	//! Asks regularly instead of waiting for an event, so that players who join later see the same. Repairing brings the part back.
	protected void Check(IEntity owner)
	{
		if (!owner || !owner.GetParent())
			return;

		if (!m_bMarked)
		{
			m_bMarked = true;
			Andx_UnimogMarkingsComponent.Mark(owner);
		}

		bool destroyed = IsWreck(owner);
		if (destroyed == m_bDestroyed)
			return;

		m_bDestroyed = destroyed;
		if (!m_sWreckModel.IsEmpty())
			Swap(owner, destroyed);
		else
			Hide(owner, destroyed);
	}

	//------------------------------------------------------------------------------------------------
	//! A hidden part must not stop anybody either: an open door would stay behind as an invisible wall
	protected void Hide(IEntity owner, bool hidden)
	{
		if (hidden)
			owner.ClearFlags(EntityFlags.VISIBLE | EntityFlags.TRACEABLE, true);
		else
			owner.SetFlags(EntityFlags.VISIBLE | EntityFlags.TRACEABLE, true);

		Physics physics = owner.GetPhysics();
		if (!physics)
			return;

		if (hidden)
			physics.ChangeSimulationState(SimulationState.NONE);
		else
			physics.ChangeSimulationState(SimulationState.COLLISION);
	}

	//------------------------------------------------------------------------------------------------
	protected void Swap(IEntity owner, bool destroyed)
	{
		if (!destroyed)
		{
			EntityUtils.SetVObjectFromPrefab(owner, EntityUtils.GetEntityPrefabName(owner));
			m_bMarked = false; // the fresh model has none yet
			return;
		}

		Resource resource = Resource.Load(m_sWreckModel);
		if (resource && resource.IsValid())
			owner.SetObject(resource.GetResource().ToVObject(), string.Empty);
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		if (GetGame() && GetGame().GetCallqueue())
			GetGame().GetCallqueue().Remove(Check);

		super.OnDelete(owner);
	}
}
