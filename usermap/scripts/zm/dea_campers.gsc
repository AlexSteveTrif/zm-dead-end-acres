// Nobody gets to sit in a dead end with their back safe.
// The stock game picks a random spot for every zombie. Behind a shut gate that means one long line of them, all from the same
// side. So zombies also dig their way in under every gate that's still shut, and stay in one place for too long and more
// than half of them come out close to you, where you aren't looking. Keep moving and nothing changes: running a loop never
// counts as camping. tools/test/camping.py uses the same numbers to check the whole park.

#using scripts\shared\array_shared;
#using scripts\shared\flag_shared;

#insert scripts\shared\shared.gsh;
#insert scripts\shared\version.gsh;

#using scripts\zm\_zm_utility;

#namespace dea_campers;

#define CAMP_RANGE 256		// you're camping for as long as you stay this close to one spot
#define CAMP_SECONDS 12		// for at least this long
#define BACKUP_RANGE 800	// how far from you they come out then
#define BACKUP_ODDS 60		// how many out of 100 of them do. The others come from anywhere, as always
#define BACKUP_VIEW 60		// degrees to either side of where you're looking that count as in front of you
#define SAME_FLOOR 24		// a spot this much higher or lower than you is on another floor, so outside when you're in a trailer

function start()
{
	level.zm_custom_spawn_location_selection = &pick_spot;	// the stock spawner asks this for every zombie

	level thread close_holes();
	level thread watch();
}

// A hole under a gate is only there while that gate is shut. After that, zombies walk through it like everybody else
function close_holes()
{
	level flag::wait_till( "zones_initialized" );	// the game switches every spot on just before this

	foreach ( zone in level.zones )
	{
		foreach ( spot in zone.a_loc_types[ "zombie_location" ] )
		{
			// The first word says how a zombie gets there. The holes have a second one: the flag their gate sets
			words = StrTok( spot.script_noteworthy, " " );

			if ( words.size > 1 )
			{
				spot thread close_when_bought( words[ 1 ] );
			}
		}
	}
}

// self = the spot where a zombie comes out
function close_when_bought( str_flag )
{
	level flag::wait_till( str_flag );
	self.is_enabled = false;
}

// Remember where everybody is, and since when
function watch()
{
	while ( true )
	{
		foreach ( player in GetPlayers() )
		{
			// Somebody who is down, or safe in the ring during a time-out, isn't camping
			if ( !zm_utility::is_player_valid( player, true ) )
			{
				player.camp_spot = undefined;
				continue;
			}

			if ( !isdefined( player.camp_spot ) || Distance2D( player.origin, player.camp_spot ) > CAMP_RANGE )
			{
				player.camp_spot = player.origin;
				player.camp_since = GetTime();
			}
		}

		wait 0.5;
	}
}

// self = a player
function is_camping()
{
	return isdefined( self.camp_spot ) && GetTime() - self.camp_since >= CAMP_SECONDS * 1000;
}

// Where the next zombie comes out. a_spots is every spot that's switched on right now
function pick_spot( a_spots )
{
	campers = [];

	foreach ( player in GetPlayers() )
	{
		if ( player is_camping() )
		{
			campers[ campers.size ] = player;
		}
	}

	if ( !campers.size || RandomInt( 100 ) >= BACKUP_ODDS )
	{
		return array::random( a_spots );
	}

	camper = array::random( campers );
	angles = camper GetPlayerAngles();
	ahead = AnglesToForward( ( 0, angles[ 1 ], 0 ) );
	near = [];
	level_with = [];
	behind = [];

	foreach ( spot in a_spots )
	{
		if ( Distance2D( spot.origin, camper.origin ) > BACKUP_RANGE )
		{
			continue;
		}

		near[ near.size ] = spot;

		if ( Abs( spot.origin[ 2 ] - camper.origin[ 2 ] ) <= SAME_FLOOR )
		{
			level_with[ level_with.size ] = spot;
		}
	}

	// One that comes out on the other side of a trailer's wall still has to walk round to the door, right in front of you
	if ( level_with.size )
	{
		near = level_with;
	}

	foreach ( spot in near )
	{
		away = ( spot.origin[ 0 ] - camper.origin[ 0 ], spot.origin[ 1 ] - camper.origin[ 1 ], 0 );

		if ( VectorDot( ahead, away ) < Cos( BACKUP_VIEW ) * Length( away ) )
		{
			behind[ behind.size ] = spot;
		}
	}

	if ( behind.size )
	{
		return array::random( behind );
	}

	if ( near.size )
	{
		return array::random( near );
	}

	return array::random( a_spots );
}
