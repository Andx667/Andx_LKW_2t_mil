//! Vehicle depot in Conflict: the game asks every entity in a parking slot for its physics. Parts without any (lamps, canvas, covers)
//! would raise one script error each, half a second of standstill on a server. They are no obstacle, the vehicle itself is
modded class SCR_EntitySpawnerSlotComponent
{
	override protected bool TraceCallback(IEntity ent)
	{
		if (!ent.GetPhysics())
			return false;

		return super.TraceCallback(ent);
	}
}
